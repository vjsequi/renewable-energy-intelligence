resource "google_pubsub_topic" "events" {
  for_each                   = local.delivery.topics
  name                       = "${local.prefix}-${each.value}"
  project                    = var.project_id
  labels                     = local.labels
  message_retention_duration = local.retention
  deletion_policy            = "PREVENT"

  message_storage_policy {
    allowed_persistence_regions = [local.region]
    enforce_in_transit          = true
  }

  lifecycle {
    precondition {
      condition     = local.delivery.retention_seconds > local.delivery.replay_hours * 3600 && local.delivery.replay_hours >= 24
      error_message = "Preserve the complete 24-hour replay window plus recovery headroom."
    }
  }
}

# Keep the raw envelope as bytes on both independent export paths. A later
# correction or schema version cannot change the interpretation of a prior receipt.
resource "google_pubsub_subscription" "warehouse" {
  project                    = var.project_id
  name                       = "${local.prefix}-${local.delivery.subscriptions.warehouse}"
  topic                      = google_pubsub_topic.events["receipts"].id
  labels                     = local.labels
  retain_acked_messages      = true
  message_retention_duration = local.retention
  expiration_policy { ttl = "" }
  deletion_policy = "PREVENT"

  bigquery_config {
    table                 = "${var.project_id}.${google_bigquery_table.receipts.dataset_id}.${google_bigquery_table.receipts.table_id}"
    service_account_email = google_service_account.workload["warehouse"].email
    write_metadata        = true
    use_topic_schema      = false
    use_table_schema      = false
  }

  depends_on = [google_bigquery_table_iam_member.export, google_service_account_iam_member.export_token]
}

resource "google_pubsub_subscription" "archive" {
  project                    = var.project_id
  name                       = "${local.prefix}-${local.delivery.subscriptions.archive}"
  topic                      = google_pubsub_topic.events["receipts"].id
  labels                     = local.labels
  retain_acked_messages      = true
  message_retention_duration = local.retention
  expiration_policy { ttl = "" }
  ack_deadline_seconds = 120
  deletion_policy      = "PREVENT"

  cloud_storage_config {
    bucket                = google_storage_bucket.archive.name
    service_account_email = google_service_account.workload["archive"].email
    filename_prefix       = "receipts/"
    filename_suffix       = ".avro"
    max_duration          = "${local.delivery.archive_batch_seconds}s"
    avro_config {
      write_metadata   = true
      use_topic_schema = false
    }
  }

  depends_on = [google_storage_bucket_iam_member.export, google_service_account_iam_member.export_token]
}

resource "google_pubsub_subscription" "consumer" {
  for_each                   = { changes = "receipts", progress = "progress" }
  project                    = var.project_id
  name                       = "${local.prefix}-${local.delivery.subscriptions[each.key]}"
  topic                      = google_pubsub_topic.events[each.value].id
  labels                     = local.labels
  retain_acked_messages      = true
  message_retention_duration = local.retention
  expiration_policy { ttl = "" }
  deletion_policy = "PREVENT"
}
