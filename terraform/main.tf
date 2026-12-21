locals {
  delivery  = yamldecode(file("${path.module}/../ops/delivery.yaml"))
  senders   = yamldecode(file("${path.module}/../ops/identity.yaml")).generation
  prefix    = "rei-${var.environment}"
  region    = local.delivery.region
  labels    = { application = "rei", environment = var.environment, managed_by = "terraform" }
  retention = "${local.delivery.retention_seconds}s"
}

provider "google" {
  project = var.project_id
  region  = local.region
}

data "google_project" "main" {
  project_id = var.project_id
}

# These identities do not receive project roles, topic access or data access.
# A later service revision must bind them to authenticated intake only.
resource "google_service_account" "sender" {
  for_each     = local.senders
  project      = var.project_id
  account_id   = "${local.prefix}-${each.value}"
  display_name = "REI ${var.environment} generation sender ${each.key}"

  lifecycle {
    precondition {
      condition = (toset(keys(local.senders)) == toset(keys(yamldecode(file("${path.module}/../config/sites.yaml"))))
      && length(distinct(values(local.senders))) == length(local.senders))
      error_message = "Each pilot site requires an independent sender."
    }
  }
}

resource "google_service_account" "workload" {
  for_each     = toset(["intake", "warehouse", "archive", "monitor", "changes"])
  project      = var.project_id
  account_id   = "${local.prefix}-${each.key}"
  display_name = "REI ${var.environment} ${each.key}"
}
