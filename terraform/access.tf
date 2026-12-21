# Only the intake workload publishes accepted events and progress.
resource "google_pubsub_topic_iam_member" "intake" {
  for_each = google_pubsub_topic.events
  project  = var.project_id
  topic    = each.value.name
  role     = "roles/pubsub.publisher"
  member   = "serviceAccount:${google_service_account.workload["intake"].email}"
}

resource "google_pubsub_subscription_iam_member" "consume" {
  for_each     = google_pubsub_subscription.consumer
  project      = var.project_id
  subscription = each.value.name
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:${google_service_account.workload[each.key == "progress" ? "monitor" : "changes"].email}"
}

# Delegate token issuance to the Pub/Sub service agent on these two accounts only.
resource "google_service_account_iam_member" "export_token" {
  for_each           = toset(["warehouse", "archive"])
  service_account_id = google_service_account.workload[each.key].name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:service-${data.google_project.main.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
}

resource "google_project_iam_custom_role" "warehouse" {
  project     = var.project_id
  role_id     = "rei_${var.environment}_receipt_writer"
  title       = "REI ${var.environment} receipt export"
  permissions = ["bigquery.tables.get", "bigquery.tables.updateData"]
}

resource "google_bigquery_table_iam_member" "export" {
  project    = var.project_id
  dataset_id = google_bigquery_table.receipts.dataset_id
  table_id   = google_bigquery_table.receipts.table_id
  role       = google_project_iam_custom_role.warehouse.name
  member     = "serviceAccount:${google_service_account.workload["warehouse"].email}"
}

resource "google_project_iam_custom_role" "archive" {
  project     = var.project_id
  role_id     = "rei_${var.environment}_archive_writer"
  title       = "REI ${var.environment} archive export"
  permissions = ["storage.buckets.get", "storage.objects.create"]
}

resource "google_storage_bucket_iam_member" "export" {
  bucket = google_storage_bucket.archive.name
  role   = google_project_iam_custom_role.archive.name
  member = "serviceAccount:${google_service_account.workload["archive"].email}"
}
