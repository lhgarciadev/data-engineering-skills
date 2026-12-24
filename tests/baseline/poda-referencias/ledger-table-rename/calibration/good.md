```yaml
  LedgerTable:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
```
`DeletionPolicy` does not apply to replacements, so without the second attribute the old table is deleted during the deploy.
