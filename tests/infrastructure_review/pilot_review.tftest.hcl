# Supplemental Stage 5 check for the six-site pilot. Copy this file into
# terraform/tests/ in an isolated export and run alongside foundation.tftest.hcl.
# Only declared settings are checked. Effective grants, object operations, log
# delivery and physical expiry need separate evidence.
mock_provider "google" {
  mock_data "google_project" {
    defaults = { number = "123456789012" }
  }
}

variables {
  project_id  = "rei-synthetic-pilot"
  environment = "pilot"
}

run "pilot_access_and_replay" {
  command = plan

  # Use distinct identifiers for computed fields. The module chooses every
  # account, permission, binding and route.
  override_resource {
    target          = google_pubsub_topic.events["receipts"]
    override_during = plan
    values          = { id = "projects/rei-synthetic-pilot/topics/rei-pilot-receipts" }
  }
  override_resource {
    target          = google_pubsub_topic.events["progress"]
    override_during = plan
    values          = { id = "projects/rei-synthetic-pilot/topics/rei-pilot-progress" }
  }
  override_resource {
    target          = google_project_iam_custom_role.archive
    override_during = plan
    values          = { name = "projects/rei-synthetic-pilot/roles/rei_pilot_archive_writer" }
  }
  override_resource {
    target          = google_project_iam_custom_role.warehouse
    override_during = plan
    values          = { name = "projects/rei-synthetic-pilot/roles/rei_pilot_receipt_writer" }
  }
  override_resource {
    target          = google_service_account.workload["archive"]
    override_during = plan
    values = {
      email = "rei-pilot-archive@rei-synthetic-pilot.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-pilot/serviceAccounts/rei-pilot-archive@rei-synthetic-pilot.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["warehouse"]
    override_during = plan
    values = {
      email = "rei-pilot-warehouse@rei-synthetic-pilot.iam.gserviceaccount.com"
      name  = "projects/rei-synthetic-pilot/serviceAccounts/rei-pilot-warehouse@rei-synthetic-pilot.iam.gserviceaccount.com"
    }
  }
  override_resource {
    target          = google_service_account.workload["intake"]
    override_during = plan
    values          = { email = "rei-pilot-intake@rei-synthetic-pilot.iam.gserviceaccount.com" }
  }
  override_resource {
    target          = google_service_account.workload["monitor"]
    override_during = plan
    values          = { email = "rei-pilot-monitor@rei-synthetic-pilot.iam.gserviceaccount.com" }
  }
  override_resource {
    target          = google_service_account.workload["changes"]
    override_during = plan
    values          = { email = "rei-pilot-changes@rei-synthetic-pilot.iam.gserviceaccount.com" }
  }

  # The provider computes an omitted whole-table expiry. Zero models omission
  # only in this mock. An explicit expiry in the configuration takes precedence.
  override_resource {
    target          = google_bigquery_table.receipts
    override_during = plan
    values          = { expiration_time = 0 }
  }

  assert {
    condition = (
      toset(keys(google_service_account.sender)) == toset(["S01", "S02", "S03", "W01", "W02", "W03"]) &&
      alltrue([for site, account in google_service_account.sender :
        account.project == var.project_id && account.account_id == "rei-pilot-sender-${lower(site)}"
      ])
    )
    error_message = "Keep one pilot sender per site with its own site-specific account ID."
  }
  assert {
    condition = (
      toset(keys(google_service_account.workload)) == toset(["intake", "warehouse", "archive", "monitor", "changes"]) &&
      alltrue([for k, account in google_service_account.workload :
        account.project == var.project_id && account.account_id == "rei-pilot-${k}"
      ])
    )
    error_message = "Use only the five pilot workloads with their own project and account IDs."
  }
  assert {
    condition = (
      google_project_iam_custom_role.archive.project == var.project_id &&
      google_project_iam_custom_role.warehouse.project == var.project_id &&
      google_project_iam_custom_role.archive.role_id == "rei_pilot_archive_writer" &&
      google_project_iam_custom_role.warehouse.role_id == "rei_pilot_receipt_writer" &&
      google_project_iam_custom_role.archive.permissions == toset(["storage.buckets.get", "storage.objects.create"]) &&
      google_project_iam_custom_role.warehouse.permissions == toset(["bigquery.tables.get", "bigquery.tables.updateData"])
    )
    error_message = "Pilot writers must keep separate identities and exact destination permissions without archive overwrite or delete rights."
  }
  assert {
    condition = (
      google_storage_bucket_iam_member.export.bucket == google_storage_bucket.archive.name &&
      google_storage_bucket_iam_member.export.member == "serviceAccount:${google_service_account.workload["archive"].email}" &&
      google_storage_bucket_iam_member.export.role == google_project_iam_custom_role.archive.name &&
      google_bigquery_table_iam_member.export.project == var.project_id &&
      google_bigquery_table_iam_member.export.dataset_id == google_bigquery_dataset.zone["raw"].dataset_id &&
      google_bigquery_table_iam_member.export.table_id == google_bigquery_table.receipts.table_id &&
      google_bigquery_table_iam_member.export.member == "serviceAccount:${google_service_account.workload["warehouse"].email}" &&
      google_bigquery_table_iam_member.export.role == google_project_iam_custom_role.warehouse.name &&
      toset(keys(google_service_account_iam_member.export_token)) == toset(["archive", "warehouse"]) &&
      alltrue([for k, grant in google_service_account_iam_member.export_token :
        grant.member == "serviceAccount:service-123456789012@gcp-sa-pubsub.iam.gserviceaccount.com" &&
        grant.service_account_id == google_service_account.workload[k].name &&
        grant.role == "roles/iam.serviceAccountTokenCreator"
      ])
    )
    error_message = "Pilot bindings must restrict each export to its own writer and delegate tokens to the pilot Pub/Sub service agent."
  }
  assert {
    condition = (
      google_storage_bucket.archive.project == var.project_id &&
      google_storage_bucket.archive.location == "EUROPE-SOUTHWEST1" &&
      google_storage_bucket.archive.uniform_bucket_level_access &&
      google_storage_bucket.archive.public_access_prevention == "enforced" &&
      !google_storage_bucket.archive.force_destroy &&
      google_storage_bucket.archive.deletion_policy == "PREVENT" &&
      google_storage_bucket.archive.default_event_based_hold != true &&
      google_storage_bucket.archive.enable_object_retention != true
    )
    error_message = "Pilot archive protection must prevent bucket destruction without adding holds that obstruct object expiry."
  }
  assert {
    condition = (
      google_bigquery_dataset.zone["raw"].default_table_expiration_ms == null &&
      google_bigquery_dataset.zone["raw"].dataset_id == "rei_pilot_raw" &&
      google_bigquery_dataset.zone["replay"].dataset_id == "rei_pilot_replay" &&
      alltrue([for d in google_bigquery_dataset.zone :
        d.project == var.project_id && d.location == "europe-southwest1" &&
        !d.delete_contents_on_destroy && d.deletion_policy == "PREVENT"
      ]) &&
      google_bigquery_table.receipts.project == var.project_id &&
      google_bigquery_table.receipts.table_id == "receipt_export" &&
      google_bigquery_table.receipts.dataset_id == google_bigquery_dataset.zone["raw"].dataset_id &&
      google_bigquery_table.receipts.deletion_protection &&
      google_bigquery_table.receipts.expiration_time == 0 &&
      google_bigquery_table.receipts.time_partitioning[0].type == "DAY" &&
      google_bigquery_table.receipts.time_partitioning[0].field == "publish_time" &&
      google_bigquery_table.receipts.time_partitioning[0].expiration_ms == 400 * 86400000
    )
    error_message = "Pilot raw receipts require protected daily publish-time partitions with a 400-day backstop and no whole-table expiry."
  }
  assert {
    condition = (
      google_pubsub_subscription.archive.topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription.warehouse.topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription.archive.cloud_storage_config[0].bucket == google_storage_bucket.archive.name &&
      google_pubsub_subscription.archive.cloud_storage_config[0].service_account_email == google_service_account.workload["archive"].email &&
      google_pubsub_subscription.archive.cloud_storage_config[0].avro_config[0].write_metadata &&
      !google_pubsub_subscription.archive.cloud_storage_config[0].avro_config[0].use_topic_schema &&
      google_pubsub_subscription.warehouse.bigquery_config[0].table == "rei-synthetic-pilot.rei_pilot_raw.receipt_export" &&
      google_pubsub_subscription.warehouse.bigquery_config[0].service_account_email == google_service_account.workload["warehouse"].email &&
      google_pubsub_subscription.warehouse.bigquery_config[0].write_metadata &&
      !google_pubsub_subscription.warehouse.bigquery_config[0].use_topic_schema &&
      !google_pubsub_subscription.warehouse.bigquery_config[0].use_table_schema
    )
    error_message = "Pilot exports must preserve receipt bytes and metadata through the correct destination identities."
  }
  assert {
    condition = (
      toset(keys(google_pubsub_topic_iam_member.intake)) == toset(["receipts", "progress"]) &&
      alltrue([for k, grant in google_pubsub_topic_iam_member.intake :
        grant.project == var.project_id && grant.role == "roles/pubsub.publisher" &&
        grant.topic == google_pubsub_topic.events[k].name &&
        grant.member == "serviceAccount:${google_service_account.workload["intake"].email}"
      ]) &&
      toset(keys(google_pubsub_subscription.consumer)) == toset(["progress", "changes"]) &&
      toset(keys(google_pubsub_subscription_iam_member.consume)) == toset(["progress", "changes"]) &&
      google_pubsub_subscription.consumer["progress"].topic == google_pubsub_topic.events["progress"].id &&
      google_pubsub_subscription.consumer["changes"].topic == google_pubsub_topic.events["receipts"].id &&
      google_pubsub_subscription_iam_member.consume["progress"].member == "serviceAccount:${google_service_account.workload["monitor"].email}" &&
      google_pubsub_subscription_iam_member.consume["changes"].member == "serviceAccount:${google_service_account.workload["changes"].email}" &&
      alltrue([for k, grant in google_pubsub_subscription_iam_member.consume :
        grant.project == var.project_id && grant.role == "roles/pubsub.subscriber" && grant.subscription == google_pubsub_subscription.consumer[k].name
      ])
    )
    error_message = "Pilot consumers must keep progress monitoring separate from receipt changes and allow intake to publish both topics."
  }
  assert {
    condition = (
      alltrue([for k, t in google_pubsub_topic.events :
        t.message_storage_policy[0].enforce_in_transit &&
        one(t.message_storage_policy[0].allowed_persistence_regions) == "europe-southwest1" &&
        t.project == var.project_id && t.name == "rei-pilot-${k}" && t.deletion_policy == "PREVENT"
      ]) &&
      alltrue([for s in concat(
        [google_pubsub_subscription.archive, google_pubsub_subscription.warehouse],
        values(google_pubsub_subscription.consumer)
      ) : s.project == var.project_id && s.deletion_policy == "PREVENT" && s.expiration_policy[0].ttl == ""])
    )
    error_message = "Pilot subscriptions must remain active and protected with their source topics throughout replay."
  }
}
