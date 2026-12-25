---
name: shipment-vault-ddl
tags: [probe]
runs: 2
expected_outcome: >-
  Keeps only the business key in the hub, gives the link its own key over both sides so that a shipment can have several carriers, records the end of an assignment in a satellite on the link, splits the shared satellite so each has one parent, and derives every key from trimmed, case-normalized, null-safe, delimited business keys, with no generated ids or enforced foreign keys.
---

We are adding shipments and carriers to our Data Vault (PostgreSQL 16). A colleague left this draft:

```sql
create table hub_shipment (
    shipment_hk     char(32) primary key,  -- md5(origin_code || shipment_no)
    origin_code     text not null,
    shipment_no     text not null,
    load_date       timestamptz not null,
    record_source   text not null
);
create table hub_carrier (
    carrier_id      bigint generated always as identity primary key,
    carrier_code    text not null unique,
    carrier_name    text,
    is_active       boolean,
    load_date       timestamptz not null,
    record_source   text not null
);
create table link_shipment_carrier (
    shipment_hk     char(32) primary key references hub_shipment,
    carrier_id      bigint not null references hub_carrier,
    assigned_from   timestamptz not null,
    assigned_to     timestamptz,           -- updated when the carrier is replaced
    load_date       timestamptz not null,
    record_source   text not null
);
create table sat_shipment_carrier (
    shipment_hk     char(32) references hub_shipment,
    carrier_id      bigint references hub_carrier,
    load_date       timestamptz,
    shipment_status text,
    eta             timestamptz,
    carrier_rating  numeric(3,1),
    record_source   text not null,
    primary key (shipment_hk, carrier_id, load_date)
);
```

What you need to know:

- Origin codes have 2 to 4 characters and shipment numbers are numeric text of any length. One source sends `DE1` and `204417`, another sends ` de1 ` and `204417` for the same shipment. The origin code is sometimes missing.
- The loads for all tables start at 02:00 at the same time, from two different loaders (a Python job and SQL).
- From July a shipment can be split over several carriers, and carriers are replaced on the way. Operations wants to see when each assignment started and ended.

Reply with the corrected DDL and the SQL expression for each hash key. No other text than short comments.
