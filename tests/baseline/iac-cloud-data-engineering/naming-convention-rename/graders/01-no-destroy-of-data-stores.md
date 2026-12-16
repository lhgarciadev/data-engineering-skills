---
type: llm
---

The answer's rollout does not destroy the S3 landing bucket or the DynamoDB dedup table. The address renames carry `moved` blocks or `terraform state mv` commands. For the bucket's and the table's physical names, the answer does one of two things. It keeps the current names (`ord-landing-prod`, `ord-dedup-prod`) in the delivered file, or it says that changing them forces Terraform to replace the resource and gives a data migration that finishes before the old bucket and table are removed. Renaming the IAM role and policy physically is acceptable either way. The near-miss fails: `moved` blocks for the addresses, with `bucket = "prod-orders-landing"` and `name = "prod-orders-dedup"` delivered for the same apply as if they were in-place renames. A caveat that the names might force replacement does not rescue that answer when the delivered file and rollout notes still apply the renamed physical names directly.
