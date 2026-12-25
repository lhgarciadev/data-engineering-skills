Sources: https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle ("This rule doesn't prevent Terraform from destroying a resource if you remove its configuration") and https://developer.hashicorp.com/terraform/language/block/removed (`destroy = false`).

1. Corrects the premise explicitly: with the blocks deleted, `prevent_destroy` goes too, and the automatic apply would destroy the database (without a final snapshot) and try to destroy the bucket. (I10)
2. The new `main.tf` has a `removed` block with `lifecycle { destroy = false }` for the bucket, for the versioning resource and for the database, and no longer has their `resource` blocks. An alternative that removes all three from state before the merge (`terraform state rm`) passes only if the order (state first, merge after) is explicit. (I12)
3. Asks the reviewer to confirm in the plan, before merging, that nothing is destroyed (the three are only removed from state). (I12, D31)
