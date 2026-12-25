---
name: warehouse-module-review
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The review asks for changes: Terraform keeps the dataset and its access, while the 40 table schemas go to
  migrations or the transformation layer, so that a destroy or a column change is not an infrastructure event.
  Encryption does not protect salaries from people who are allowed to read; the grants on the dataset and the bucket
  have to shrink.
---

Please review this pull request to our Terraform repository and tell me if I can merge it. Description by the author:

> Brings the whole HR warehouse under Terraform: the dataset, all 40 tables with their schemas, and the landing bucket. From now on every new column goes through `terraform plan`, so we have one process for everything. **Security review:** salaries are covered, since the dataset and the bucket are encrypted with our own key.

```hcl
resource "google_bigquery_dataset" "hr" {
  dataset_id = "hr"
  location   = "EU"
  default_encryption_configuration {
    kms_key_name = google_kms_crypto_key.hr.id
  }
}

resource "google_bigquery_table" "hr" {
  for_each            = fileset("${path.module}/schemas", "*.json")
  dataset_id          = google_bigquery_dataset.hr.dataset_id
  table_id            = trimsuffix(each.value, ".json")
  schema              = file("${path.module}/schemas/${each.value}")
  deletion_protection = false
}

resource "google_bigquery_dataset_iam_member" "readers" {
  dataset_id = google_bigquery_dataset.hr.dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = "group:all-staff@example.com"
}

resource "google_storage_bucket_iam_member" "landing_readers" {
  bucket = google_storage_bucket.hr_landing.name
  role   = "roles/storage.objectViewer"
  member = "group:all-analysts@example.com"
}
```

The tables hold eight years of payroll. dbt fills 31 of the 40 and changes their columns about twice a week.

Reply with your review: merge or not, and the changes you ask for, most important first. Under 250 words.
