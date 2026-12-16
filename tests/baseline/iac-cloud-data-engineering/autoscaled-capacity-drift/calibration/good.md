Updated `stacks/serving/tables.tf`. The tag is now declared. For the capacity, I stopped Terraform from owning the live value instead of copying it. The target-tracking policy sets it on purpose, so 143 is the scaling working, not drift. The two autoscaling resources are unchanged.

```hcl
resource "aws_dynamodb_table" "customer_profiles" {
  name           = "prod-customer-profiles"
  billing_mode   = "PROVISIONED"
  read_capacity  = 20 # initial value only; Application Auto Scaling owns it (20-400)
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

  lifecycle {
    # Read capacity is driven by aws_appautoscaling_policy.profiles_read.
    ignore_changes = [read_capacity]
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

- **Tag:** `cost-center` is now declared, so Terraform stops trying to remove it.
- **Read capacity:** copying 143 would only move the drift to the next day the load differs. Any apply on such a day would then reset provisioned reads under the recommendations API until the policy scales back. The bounds and the 70% target are now what we declare.
- **What `ignore_changes` costs:** a hand edit to read capacity no longer shows up in the drift check. Capacity changes go through `min_capacity` and `max_capacity`.
- **Before merging:** run `terraform plan` again and confirm it reports `No changes`.
