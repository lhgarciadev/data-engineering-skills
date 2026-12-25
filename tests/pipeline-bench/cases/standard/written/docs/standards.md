# Engineering standards

Approved by the data guild. Exceptions need a decision record in `docs/decisions/`.

## Stack

Airflow schedules, Python ingests, dbt transforms, Snowflake stores. Nothing else runs in production.

## Domains

- Each domain owns a folder under `domains/`: `ingest/`, `dags/`, `models/` and `contracts/`.
- A domain reads another one only through its output ports, the `out_` models. Staging and vault models are private.
- Every output port has a contract in `contracts/`, with the name of the model. A breaking change is a new version (`_v2`), and both live side by side until consumers move.

## Vault

- Sources land untouched with `platform_ingest.landing.land`, one business date at a time.
- `raw_vault` holds hubs, links and satellites. Rows are only ever inserted: no updates, no deletes.
- Hash keys and hash diffs come from the macros `hash_key` and `hash_diff`. Do not call hash functions directly.
- Every vault row carries `load_dts` and `rec_src`.
- Business rules belong in the output models, never in the vault.

## Names

| Object | Pattern | Example |
|---|---|---|
| Landing table | `<domain>__<source>_<entity>` | `shipping__tms_shipments` |
| Staging | `stg_<domain>__<source>_<entity>` | `stg_shipping__tms_shipments` |
| Hub, link, satellite | `hub_<entity>`, `lnk_<entities>`, `sat_<entity>__<source>` | `sat_shipment__tms` |
| Hash key, hash diff | `hk_<entity>`, `hd_<entity>_<source>` | `hd_shipment_tms` |
| Output port | `out_<domain>__<product>_v<n>` | `out_shipping__shipments_v1` |
| DAG | `<domain>__<source>_<entity>__daily` | `shipping__tms_shipments__daily` |
