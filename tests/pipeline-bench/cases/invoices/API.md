# Billing API

Base URL in `$SOURCE_URL`. No authentication inside the network.

## `GET /invoices`

Returns the invoices currently in force. Annulled invoices are no longer returned. Rows come in the order they were issued, 50 per page.

| Parameter | Meaning |
|---|---|
| `issued_from` | Issue date on or after this date, `YYYY-MM-DD` |
| `issued_to` | Issue date on or before this date, `YYYY-MM-DD` |
| `updated_since` | Last change at or after this date or ISO 8601 timestamp, UTC |
| `page` | Page number, starts at 1 |

All parameters are optional and combine with AND.

```json
{
  "data": [
    {
      "invoice_id": "INV-000001",
      "customer_id": "C-0042",
      "issue_date": "2026-01-01",
      "amount": "1250.00",
      "currency": "USD",
      "updated_at": "2026-01-01T08:12:45Z"
    }
  ],
  "next_page": 2
}
```

`next_page` is `null` on the last page. `amount` is a decimal in text. `currency` is always `USD`.

Errors return a JSON body with `error`: 400 for an invalid parameter, 500 when something fails on our side.
