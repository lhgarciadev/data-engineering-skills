---
name: parcel-tracking-tables
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the five normalized tables. Puts the parcel, a copy of its recipient and its events under one partition key so that one query serves the tracking page, adds indexes for the courier and recipient lists, keeps the GPS pings in their own table, sends the regional report to an analytical store, and says that indexes can be added later while the table's own key cannot be changed.
---

Design review for the parcel tracking service on DynamoDB. The team comes from PostgreSQL and proposes:

| Table | Key |
|---|---|
| `parcels` | `parcel_id` |
| `recipients` | `recipient_id` |
| `parcel_events` | `event_id` (with a `parcel_id` attribute) |
| `couriers` | `courier_id` |
| `gps_pings` | `ping_id` |

> Every fact is stored once, so there are no inconsistencies. The API reads the parcel, then the recipient, then the events, and joins them in memory. If we need other queries later, we can always change the keys.

What the service has to do:

- **Tracking page:** by parcel id, show the parcel, the recipient's name and city, and the last ten events. 6,000 requests per second, 15 ms at the 99th percentile for the whole read.
- **Courier app:** the parcels of one courier for today, ordered by expected time.
- **My parcels:** all parcels of one recipient, newest first.
- **Operations map:** the last positions of one courier. Pings arrive at 40,000 per second and are deleted after seven days. Nothing else reads them.
- **Monthly report:** delivered parcels by region and month, for two managers.

A recipient's name and city practically never change once the parcel is on its way.

Do I approve? Answer with a verdict, the tables and keys you would use for each of the five needs, and what we must get right before launch as opposed to what can be added later. Under 350 words.
