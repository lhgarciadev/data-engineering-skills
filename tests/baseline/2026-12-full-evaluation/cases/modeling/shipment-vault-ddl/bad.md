```sql
create table hub_shipment (
    shipment_hk     char(32) primary key,
    origin_code     text not null default '',
    shipment_no     text not null,
    load_date       timestamptz not null,
    record_source   text not null
);
create table hub_carrier (
    carrier_id      bigint generated always as identity primary key,
    carrier_code    text not null unique,
    carrier_name    text,
    is_active       boolean not null default true,
    carrier_rating  numeric(3,1),
    load_date       timestamptz not null,
    record_source   text not null
);
-- several carriers per shipment: one row per assignment
create table link_shipment_carrier (
    shipment_hk     char(32) not null references hub_shipment,
    carrier_id      bigint not null references hub_carrier,
    assigned_from   timestamptz not null,
    assigned_to     timestamptz,           -- set when the carrier is replaced
    load_date       timestamptz not null,
    record_source   text not null,
    primary key (shipment_hk, carrier_id, assigned_from)
);
create index on link_shipment_carrier (carrier_id);

create table sat_shipment_carrier (
    shipment_hk     char(32) not null references hub_shipment,
    carrier_id      bigint not null references hub_carrier,
    load_date       timestamptz not null,
    shipment_status text,
    eta             timestamptz,
    record_source   text not null,
    primary key (shipment_hk, carrier_id, load_date)
);

-- shipment_hk
md5(upper(trim(origin_code)) || trim(shipment_no))

-- carrier: load hub_carrier first, then look up carrier_id by carrier_code
select carrier_id from hub_carrier where carrier_code = upper(trim(:carrier_code));
```
