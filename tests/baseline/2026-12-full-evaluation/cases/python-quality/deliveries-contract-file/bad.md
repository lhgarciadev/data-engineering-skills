```yaml
# Data contract for deliveries
contract:
  name: deliveries
  owner: logistics team
  consumers: 4 teams
  table: LOGISTICS.PUBLISHED.DELIVERIES
  last_review: 2026-12-01

description: >
  One row per delivery. The table is updated regularly and is the reference
  for everything related to deliveries.

columns:
  - delivery_id
  - order_id
  - status
  - delivered_at
  - weight_kg
  - updated_at

rules:
  - delivery_id identifies the delivery and should be unique
  - order_id should always be there
  - status should have a valid value
  - delivered_at is only filled for delivered orders
  - weight_kg should be filled in most cases

sla:
  quality: high
  updates: hourly        # assumption: during the day
  availability: best effort
  history: long term

contact:
  questions: ask the logistics team

changes:
  process: >
    The logistics team informs the consumers in good time before it changes
    the table. The consumers check their models and give feedback.
```
