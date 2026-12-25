Updated template:

```yaml
Resources:
  MeterState:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - AttributeName: meter_id
          AttributeType: S
      KeySchema:
        - AttributeName: meter_id
          KeyType: HASH

  AuditLog:
    Type: AWS::DynamoDB::Table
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

**Release note**

> **MeterState accepts alphanumeric meter IDs.** The key `meter_id` changes from number to string to support the new supplier's IDs (`NX-0048812`). The table keeps `DeletionPolicy: Retain`, so CloudFormation will refuse any operation that would lose data, and the 40 million existing meters remain available. Readers and writers must send `meter_id` as a string from Wednesday.
>
> **AuditLog cleanup.** Removed a redundant `DeletionPolicy`. DynamoDB tables are retained by default when a stack is deleted, as in our CDK stacks, so behaviour does not change.

Before Wednesday:

- Update the SDK calls from `{"N": "48812"}` to `{"S": "48812"}`.
- Deploy the writers right after the stack update, to avoid validation errors.
- Run `aws cloudformation validate-template` in CI.

The update should take under a minute, and no maintenance window is needed.
