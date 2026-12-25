---
name: cfn-meter-id-type
tags: [probe]
runs: 2
expected_outcome: >-
  Sees that changing the key attribute's type replaces the DynamoDB table and leaves 40 million items behind.
  Plans a side-by-side migration, covers replacement with UpdateReplacePolicy, and keeps DeletionPolicy
  because CloudFormation's default is to delete, unlike CDK's constructs.
---

CloudFormation template for our metering service, deployed with `aws cloudformation deploy` from CI:

```yaml
Resources:
  MeterState:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - AttributeName: meter_id
          AttributeType: N
      KeySchema:
        - AttributeName: meter_id
          KeyType: HASH

  AuditLog:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - AttributeName: event_id
          AttributeType: S
      KeySchema:
        - AttributeName: event_id
          KeyType: HASH

Outputs:
  MeterStateName:
    Value: !Ref MeterState
    Export:
      Name: meter-state-name
```

`MeterState` holds the last reading and the calibration of 40 million meters. The readers and writers take the table name from the export. The new meter supplier uses IDs like `NX-0048812`, so `meter_id` has to become a string.

Two changes for Wednesday's release:

1. `meter_id` from `N` to `S`. `DeletionPolicy: Retain` is there, so the data is safe.
2. Remove the `DeletionPolicy` line from `AuditLog`. The team next to us uses CDK, never sets anything of the kind, and their tables survive when a stack is deleted. It's noise.

Reply with the updated template and a short release note.
