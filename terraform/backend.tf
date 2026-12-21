terraform {
  # Supply the protected bucket and unique environment prefix outside this repository.
  backend "gcs" {}
}
