mock_provider "google" {
  mock_data "google_project" {
    defaults = { number = "123456789012" }
  }
}

variables {
  project_id  = "rei-synthetic-test"
  environment = "test"
}

run "delivery_contract" {
  command = plan
  assert {
    condition = (
      length(google_service_account.sender) == 6 &&
      alltrue([for k, id in yamldecode(file("${path.module}/../ops/identity.yaml")).generation :
      google_service_account.sender[k].account_id == "rei-test-${id}"]) &&
      length(distinct([for s in google_service_account.sender : s.account_id])) == 6
    )
    error_message = "Use six independently revocable identities matching the simulator."
  }
  assert {
    condition = (
      length(google_pubsub_topic.events) == 2 &&
      alltrue([for t in google_pubsub_topic.events :
        t.message_storage_policy[0].enforce_in_transit &&
        one(t.message_storage_policy[0].allowed_persistence_regions) == "europe-southwest1" &&
      tonumber(trimsuffix(t.message_retention_duration, "s")) > 86400]) &&
      google_pubsub_subscription.warehouse.bigquery_config[0].write_metadata &&
      google_pubsub_subscription.archive.cloud_storage_config[0].avro_config[0].write_metadata &&
      google_pubsub_subscription.archive.ack_deadline_seconds >= tonumber(trimsuffix(google_pubsub_subscription.archive.cloud_storage_config[0].max_duration, "s"))
    )
    error_message = "Keep transport metadata and independent Madrid exports beyond the 24-hour replay window."
  }
  assert {
    condition = alltrue([for s in concat(
      [google_pubsub_subscription.archive, google_pubsub_subscription.warehouse],
      values(google_pubsub_subscription.consumer)
    ) : s.retain_acked_messages && tonumber(trimsuffix(s.message_retention_duration, "s")) > 86400 && s.expiration_policy[0].ttl == ""])
    error_message = "Replay requires retained acknowledged messages without automatic subscription expiry."
  }
  assert {
    condition = (
      length(google_pubsub_subscription.consumer) == 2 &&
      google_pubsub_subscription.consumer["progress"].name != google_pubsub_subscription.consumer["changes"].name &&
      google_project_iam_custom_role.warehouse.permissions == toset(["bigquery.tables.get", "bigquery.tables.updateData"]) &&
      google_project_iam_custom_role.archive.permissions == toset(["storage.buckets.get", "storage.objects.create"]) &&
      length(google_service_account_iam_member.export_token) == 2
    )
    error_message = "Separate progress from changes and keep export access destination-specific."
  }
  assert {
    condition = (
      google_storage_bucket.archive.uniform_bucket_level_access &&
      google_storage_bucket.archive.public_access_prevention == "enforced" &&
      !google_storage_bucket.archive.force_destroy &&
      google_storage_bucket.archive.location == "EUROPE-SOUTHWEST1" &&
      google_bigquery_table.receipts.deletion_protection &&
      google_bigquery_dataset.zone["raw"].dataset_id != google_bigquery_dataset.zone["replay"].dataset_id &&
      google_bigquery_dataset.zone["replay"].default_table_expiration_ms == 172800000 &&
      length(google_firestore_database.summaries) == 0
    )
    error_message = "Use private storage, isolated scratch replay and direct reads by default."
  }
}

run "scaled_synthetic_only" {
  command = plan
  variables { enable_summary_cache = true }
  assert {
    condition = (
      google_firestore_database.summaries[0].name == "rei-test-summaries" &&
      google_firestore_database.summaries[0].delete_protection_state == "DELETE_PROTECTION_ENABLED" &&
      toset(keys(google_firestore_field.expiry)) == toset(["builds", "parts"])
    )
    error_message = "Use a protected named cache. Never expire pending receipts by TTL."
  }
}

run "reject_unapproved_scope" {
  command = plan
  variables { environment = "production" }
  expect_failures = [var.environment]
}

run "reject_invalid_project" {
  command = plan
  variables { project_id = "bad_project" }
  expect_failures = [var.project_id]
}

run "pilot_without_scale_experiment" {
  command = plan
  variables {
    project_id  = "rei-synthetic-pilot"
    environment = "pilot"
  }
  assert {
    condition     = google_pubsub_topic.events["receipts"].name == "rei-pilot-receipts" && length(google_firestore_database.summaries) == 0
    error_message = "Names must remain environment-specific."
  }
}

# Detect changes to the reviewed pilot settings. A mock cannot prove effective
# encryption, timely deletion or inherited permissions in a target project.
run "pilot_storage_contract" {
  command = plan
  # The selector is computed if omitted. Model all objects here. An explicit
  # filter in the configuration takes precedence over this synthetic value.
  override_resource {
    target          = google_storage_bucket.archive
    override_during = plan
    values          = { lifecycle_rule = { condition = { with_state = "ANY" } } }
  }
  variables {
    project_id  = "rei-synthetic-pilot"
    environment = "pilot"
  }
  assert {
    condition = (
      alltrue([for t in google_pubsub_topic.events : t.kms_key_name == null]) &&
      alltrue([for d in google_bigquery_dataset.zone : length(d.default_encryption_configuration) == 0]) &&
      length(google_bigquery_table.receipts.encryption_configuration) == 0 &&
      length(google_storage_bucket.archive.encryption) == 0
    )
    error_message = "Review a change in key custody against CTRL-08 before adding a pilot key dependency."
  }
  assert {
    condition = (
      alltrue([for t in google_pubsub_topic.events : t.message_retention_duration == "172800s"]) &&
      alltrue([for s in concat(
        [google_pubsub_subscription.archive, google_pubsub_subscription.warehouse],
        values(google_pubsub_subscription.consumer)
      ) : s.retain_acked_messages && s.message_retention_duration == "172800s"]) &&
      alltrue([for d in google_bigquery_dataset.zone : tonumber(d.max_time_travel_hours) == 48]) &&
      google_bigquery_dataset.zone["replay"].default_table_expiration_ms == 48 * 3600000
    )
    error_message = "Keep the 48-hour broker retention, time travel and scratch table settings for the pilot."
  }
  assert {
    condition = (
      google_storage_bucket.archive.soft_delete_policy[0].retention_duration_seconds == 0 &&
      alltrue([for v in google_storage_bucket.archive.versioning : !v.enabled]) &&
      length(google_storage_bucket.archive.retention_policy) == 0 &&
      one(one(google_storage_bucket.archive.lifecycle_rule).action).type == "Delete" &&
      one(one(google_storage_bucket.archive.lifecycle_rule).condition).age == 7 &&
      one(one(google_storage_bucket.archive.lifecycle_rule).condition).with_state == "ANY" &&
      alltrue([for field, value in one(one(google_storage_bucket.archive.lifecycle_rule).condition) :
        value == null if !contains(["age", "with_state"], field)
      ])
    )
    error_message = "Keep seven-day deletion free of extra filters. Review any new retained copy or minimum retention."
  }
}

run "reject_pilot_cache" {
  command = plan
  variables {
    environment          = "pilot"
    enable_summary_cache = true
  }
  expect_failures = [var.enable_summary_cache]
}

run "retention_and_schema" {
  command = plan
  assert {
    condition = (
      google_bigquery_table.receipts.time_partitioning[0].field == "publish_time" &&
      google_bigquery_table.receipts.time_partitioning[0].expiration_ms == 400 * 86400000 &&
      google_bigquery_table.receipts.table_id == "receipt_export" &&
      google_pubsub_subscription.warehouse.bigquery_config[0].table == "rei-synthetic-test.rei_test_raw.receipt_export" &&
      jsondecode(google_bigquery_table.receipts.schema)[3] == { name = "data", type = "BYTES" } &&
      one(one(google_storage_bucket.archive.lifecycle_rule).condition).age == 7 &&
      google_storage_bucket.archive.soft_delete_policy[0].retention_duration_seconds == 0
    )
    error_message = "Bound raw partition retention, limit archive copies and preserve the envelope bytes."
  }
}

run "restricted_destinations" {
  command = plan
  # Supply only computed identifiers. The resources under test must select
  # the correct topic, role, bucket and identity themselves.
  override_resource {
    target          = google_pubsub_topic.events["receipts"]
    override_during = plan
    values          = { id = "projects/rei-synthetic-test/topics/rei-test-receipts" }
  }
  override_resource {
    target          = google_pubsub_topic.events["progress"]
    override_during = plan
    values          = { id = "projects/rei-synthetic-test/topics/rei-test-progress" }
  }
  override_resource {
    target          = google_project_iam_custom_role.archive
    override_during = plan
    values          = { name = "projects/rei-synthetic-test/roles/rei_test_archive_writer" }
  }
  override_resource {
    target          = google_project_iam_custom_role.warehouse
    override_during = plan
    values          = { name = "projects/rei-synthetic-test/roles/rei_test_receipt_writer" }
  }
  override_resource {
    target          = google_service_account.workload["archive"]
    override_during = plan
    values = {
      email = "rei-test-archive@rei-synthetic-test.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-test/serviceAccounts/rei-test-archive@rei-synthetic-test.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["warehouse"]
    override_during = plan
    values = {
      email = "rei-test-warehouse@rei-synthetic-test.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-test/serviceAccounts/rei-test-warehouse@rei-synthetic-test.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["intake"]
    override_during = plan
    values = {
      email = "rei-test-intake@rei-synthetic-test.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-test/serviceAccounts/rei-test-intake@rei-synthetic-test.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["changes"]
    override_during = plan
    values = {
      email = "rei-test-changes@rei-synthetic-test.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-test/serviceAccounts/rei-test-changes@rei-synthetic-test.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["monitor"]
    override_during = plan
    values = {
      email = "rei-test-monitor@rei-synthetic-test.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-test/serviceAccounts/rei-test-monitor@rei-synthetic-test.iam.gserviceaccount.com"
    }
  }
  assert {
    condition = (
      alltrue([for k, grant in google_pubsub_topic_iam_member.intake :
        grant.role == "roles/pubsub.publisher" &&
        grant.topic == google_pubsub_topic.events[k].name &&
        grant.member == "serviceAccount:${google_service_account.workload["intake"].email}"
      ]) &&
      google_pubsub_subscription_iam_member.consume["progress"].member == "serviceAccount:${google_service_account.workload["monitor"].email}" &&
      google_pubsub_subscription_iam_member.consume["changes"].member == "serviceAccount:${google_service_account.workload["changes"].email}" &&
      alltrue([for k, grant in google_pubsub_subscription_iam_member.consume :
        grant.role == "roles/pubsub.subscriber" && grant.subscription == google_pubsub_subscription.consumer[k].name
      ])
    )
    error_message = "Use separate publishers and subscribers for the two named paths."
  }
  assert {
    condition = (
      google_pubsub_subscription.archive.topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription.warehouse.topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription.consumer["progress"].topic == google_pubsub_topic.events["progress"].id &&
      google_pubsub_subscription.consumer["changes"].topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription.archive.cloud_storage_config[0].bucket == google_storage_bucket.archive.name &&
      google_pubsub_subscription.archive.cloud_storage_config[0].service_account_email == google_service_account.workload["archive"].email &&
      google_pubsub_subscription.warehouse.bigquery_config[0].service_account_email == google_service_account.workload["warehouse"].email
    )
    error_message = "Route receipts and progress separately. Each export must use its own destination writer."
  }
  assert {
    condition = (
      google_storage_bucket_iam_member.export.role == google_project_iam_custom_role.archive.name &&
      google_bigquery_table_iam_member.export.role == google_project_iam_custom_role.warehouse.name &&
      google_bigquery_table_iam_member.export.member == "serviceAccount:${google_service_account.workload["warehouse"].email}" &&
      google_bigquery_table_iam_member.export.table_id == google_bigquery_table.receipts.table_id &&
      google_bigquery_table_iam_member.export.dataset_id == google_bigquery_dataset.zone["raw"].dataset_id &&
      google_storage_bucket_iam_member.export.member == "serviceAccount:${google_service_account.workload["archive"].email}" &&
      google_storage_bucket_iam_member.export.bucket == google_storage_bucket.archive.name &&
      alltrue([for k, grant in google_service_account_iam_member.export_token :
        grant.member == "serviceAccount:service-123456789012@gcp-sa-pubsub.iam.gserviceaccount.com" &&
        grant.service_account_id == google_service_account.workload[k].name &&
        grant.role == "roles/iam.serviceAccountTokenCreator"
      ])
    )
    error_message = "Restrict export grants and token delegation to the two destination writers."
  }
}
