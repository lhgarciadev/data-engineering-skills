```yaml
  LedgerTable:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    Properties:
      TableName: prod-payments-ledger
```
Rollout: deploy. The rename creates a new table and `ledger` is retained. Copy the entries the next day.
