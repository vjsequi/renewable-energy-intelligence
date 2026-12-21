# No default grants to project readers or editors. Check inherited IAM separately.
resource "google_bigquery_dataset" "zone" {
  for_each                    = toset(["raw", "replay"])
  project                     = var.project_id
  dataset_id                  = "rei_${var.environment}_${each.key}"
  location                    = local.region
  labels                      = local.labels
  delete_contents_on_destroy  = false
  deletion_policy             = "PREVENT"
  default_table_expiration_ms = each.key == "replay" ? local.delivery.replay_dataset_hours * 3600000 : null
  max_time_travel_hours       = 48

  access {
    role          = "OWNER"
    special_group = "projectOwners"
  }
}

resource "google_bigquery_table" "receipts" {
  project             = var.project_id
  dataset_id          = google_bigquery_dataset.zone["raw"].dataset_id
  table_id            = local.delivery.warehouse.table
  description         = "Private Pub/Sub export. Decode the versioned data envelope before dbt staging."
  labels              = local.labels
  deletion_protection = true
  schema              = jsonencode(local.delivery.warehouse.columns)

  time_partitioning {
    type          = "DAY"
    field         = "publish_time"
    expiration_ms = local.delivery.raw_partition_limit_days * 86400000
  }
}

# Short-lived replay copy only. The authoritative receipt is in BigQuery.
resource "google_storage_bucket" "archive" {
  project                     = var.project_id
  name                        = "${var.project_id}-${local.prefix}-replay"
  location                    = upper(local.region)
  labels                      = local.labels
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false
  deletion_policy             = "PREVENT"

  soft_delete_policy {
    retention_duration_seconds = 0
  }

  lifecycle_rule {
    action { type = "Delete" }
    condition { age = local.delivery.archive_lifetime_days }
  }
}

resource "google_firestore_database" "summaries" {
  count                   = var.enable_summary_cache ? 1 : 0
  project                 = var.project_id
  name                    = "${local.prefix}-summaries"
  location_id             = local.region
  type                    = "FIRESTORE_NATIVE"
  delete_protection_state = "DELETE_PROTECTION_ENABLED"
  deletion_policy         = "PREVENT"
}

# TTL is housekeeping for superseded pages, never a freshness or permission check.
resource "google_firestore_field" "expiry" {
  for_each   = var.enable_summary_cache ? toset(["builds", "parts"]) : toset([])
  project    = var.project_id
  database   = google_firestore_database.summaries[0].name
  collection = each.key
  field      = "expires_at"
  ttl_config {}
}
