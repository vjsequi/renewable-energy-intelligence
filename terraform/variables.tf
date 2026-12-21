variable "project_id" {
  description = "Existing dedicated project for this environment, with the reviewed APIs already enabled."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "Use a valid Google Cloud project ID."
  }
}

variable "environment" {
  description = "Isolated synthetic test or six-site simulated pilot. Use separate projects and state."
  type        = string
  nullable    = false
  validation {
    condition     = contains(["test", "pilot"], var.environment)
    error_message = "Only test and pilot environments are in scope."
  }
}

variable "enable_summary_cache" {
  description = "Opt into the isolated Firestore scale experiment in the test project only."
  type        = bool
  default     = false
  nullable    = false
  validation {
    condition     = !var.enable_summary_cache || var.environment == "test"
    error_message = "The six-site pilot uses direct reads. The scale experiment belongs in test."
  }
}
