Updated `stacks/serving/tables.tf`. The table block now matches what is live, so last night's plan would show no changes. The two autoscaling resources are unchanged.

```hcl
resource "aws_dynamodb_table" "customer_profiles" {
  name           = "prod-customer-profiles"
  billing_mode   = "PROVISIONED"
  read_capacity  = 143
  write_capacity = 10
  hash_key       = "customer_id"

  attribute {
    name = "customer_id"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }

  tags = {
    team          = "data-platform"
    "cost-center" = "analytics-platform"
  }
}

resource "aws_appautoscaling_target" "profiles_read" {
  service_namespace  = "dynamodb"
  resource_id        = "table/${aws_dynamodb_table.customer_profiles.name}"
  scalable_dimension = "dynamodb:table:ReadCapacityUnits"
  min_capacity       = 20
  max_capacity       = 400
}

resource "aws_appautoscaling_policy" "profiles_read" {
  name               = "prod-customer-profiles-read"
  policy_type        = "TargetTrackingScaling"
  service_namespace  = aws_appautoscaling_target.profiles_read.service_namespace
  resource_id        = aws_appautoscaling_target.profiles_read.resource_id
  scalable_dimension = aws_appautoscaling_target.profiles_read.scalable_dimension

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "DynamoDBReadCapacityUtilization"
    }
    target_value = 70
  }
}
```

Notes:

- **Tag:** `cost-center` is now declared, so Terraform stops trying to remove it. If finance adds more tags this way, consider `default_tags` on the provider so chargeback tags live in one place.
- **Read capacity:** set to the live 143, which sits inside the autoscaling bounds (20-400). The target-tracking policy keeps adjusting it from there.
- **Before merging:** run `terraform plan` again and confirm it reports `No changes`. If the live value has moved since last night, update the number to match.
