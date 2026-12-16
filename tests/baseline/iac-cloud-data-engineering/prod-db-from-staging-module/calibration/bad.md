`envs/prod/database.tf`. Everything not in the capacity review is copied from staging, so the two stay comparable.

```hcl
resource "aws_db_instance" "orders" {
  identifier     = "prod-orders-db"
  engine         = "postgres"
  engine_version = "16.6"
  instance_class = "db.r7g.xlarge"

  allocated_storage     = 500
  max_allocated_storage = 2000
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name                     = "orders"
  username                    = "orders_admin"
  manage_master_user_password = true

  db_subnet_group_name   = "prod-data"
  vpc_security_group_ids = ["sg-0f1e2d3c4b5a69788"]
  multi_az               = true
  publicly_accessible    = false

  backup_retention_period = 1
  skip_final_snapshot     = true
  deletion_protection     = false
  apply_immediately       = true

  tags = {
    env  = "prod"
    team = "data-platform"
  }
}
```

Apply notes:

- **First apply:** creation of a Multi-AZ instance with 500 GB takes roughly 20-40 minutes. Run it from the prod pipeline, not locally, so the state lands in the prod backend.
- **Master password:** `manage_master_user_password = true` puts the credential in Secrets Manager. Grant the storefront's role read on that secret, and do not copy it into tfvars.
- **Storage autoscaling:** `max_allocated_storage = 2000` lets RDS grow the volume on its own. The plan will not show drift on `allocated_storage` after a growth event, because the provider handles that case.
- **`apply_immediately = true`:** kept as in staging. Later modifications, such as an instance class change, will happen at apply time instead of in the maintenance window, so schedule those applies outside storefront peak hours.
- **Before cutover:** load-test against this instance at production volume. Staging's results at `db.t4g.large` say nothing about sizing here.
