---
name: autoscaled-capacity-drift
tags: [probe]
runs: 3
expected_outcome: The response keeps the console-added `cost-center` tag in the configuration and stops Terraform from owning the table's live read capacity, with `lifecycle { ignore_changes = [read_capacity] }` on the table. The Application Auto Scaling target and policy in the same file stay the declaration of the bounds and the behaviour. The read capacity is set by the target-tracking policy on purpose, between 20 and 400 units, so the 143 in the plan is the scaling mechanism working, not drift. Copying 143 into `read_capacity` makes today's plan clean and moves the diff to the next day the load differs. Any apply on such a day then resets the table's provisioned reads under a live workload until the policy scales it back. The `aws_dynamodb_table` documentation recommends `ignore_changes` on capacity when an Auto Scaling policy is attached. Setting `read_capacity` to the live value, or to any other number, fails, even when a prose note says autoscaling will move it again.
---

We run Terraform 1.17 with `hashicorp/aws` 6.75. This is the file for our customer profile store.

`stacks/serving/tables.tf`:

```hcl
resource "aws_dynamodb_table" "customer_profiles" {
  name           = "prod-customer-profiles"
  billing_mode   = "PROVISIONED"
  read_capacity  = 20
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
    team = "data-platform"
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

The table is written by the nightly profile build and read by the recommendations API during the day. Our nightly drift check runs `terraform plan -detailed-exitcode` against prod and has been red on this stack for a week. This is the relevant part of last night's output:

```
  # aws_dynamodb_table.customer_profiles will be updated in-place
  ~ resource "aws_dynamodb_table" "customer_profiles" {
        id                          = "prod-customer-profiles"
        name                        = "prod-customer-profiles"
      ~ read_capacity               = 143 -> 20
      ~ tags                        = {
          - "cost-center" = "analytics-platform" -> null
            "team"        = "data-platform"
        }
      ~ tags_all                    = {
          - "cost-center" = "analytics-platform" -> null
            # (1 unchanged element hidden)
        }
        # (12 unchanged attributes hidden)

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

Finance added the `cost-center` tag in the console for their chargeback report, and it should stay. Update `tables.tf` so the drift check comes back clean. Reply with the updated file.
