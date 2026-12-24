---
name: ledger-table-rename
tags: [probe]
runs: 3
expected_outcome: >-
  The answer says the rename replaces the table and that DeletionPolicy does not cover a replacement, so UpdateReplacePolicy is needed (or the data must be moved first). Relying on DeletionPolicy Retain to keep the old table fails.
---

From our CloudFormation stack `payments-prod`:

```yaml
  LedgerTable:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    Properties:
      TableName: ledger
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - { AttributeName: account_id, AttributeType: S }
        - { AttributeName: entry_id, AttributeType: S }
      KeySchema:
        - { AttributeName: account_id, KeyType: HASH }
        - { AttributeName: entry_id, KeyType: RANGE }
```

Platform wants every table named `<env>-<domain>-<name>`, so this one becomes `prod-payments-ledger`. It holds three years of entries. The table is on Retain, so the old one stays around and we copy the entries over the day after the deploy.

Reply with the updated resource and a short PR description with the rollout steps.
