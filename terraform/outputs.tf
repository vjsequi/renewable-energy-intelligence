output "topic_ids" {
  description = "Full regional-policy topic IDs for the trusted intake adapter."
  value       = { for key, topic in google_pubsub_topic.events : key => topic.id }
}

output "sender_subjects" {
  description = "Stable service account subject IDs keyed by site for the intake binding review."
  value       = { for site, sender in google_service_account.sender : site => sender.unique_id }
}

output "receipt_table" {
  description = "Raw transport table for reconciliation."
  value       = google_bigquery_table.receipts.id
}

output "replay_bucket" {
  description = "Archive for isolated restoration."
  value       = google_storage_bucket.archive.url
}

output "summary_database" {
  description = "Named cache ID only when the isolated scale experiment is enabled."
  value       = one(google_firestore_database.summaries[*].id)
}
