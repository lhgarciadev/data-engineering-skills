---
name: warehouse-savings-kpi
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects terabytes scanned as the common metric and names what drives the bill on each platform: bytes only for
  BigQuery on-demand (billing model to be confirmed), warehouse running time on Snowflake, provisioned DWU hours
  on Synapse dedicated, shared capacity on Fabric.
---

Our VP of finance wants a single KPI for the analytics cost program and has asked for my opinion by tomorrow. The draft:

> **KPI: TB scanned per month, all platforms, target -30% by June.**
> Less data scanned means a lower bill. Two analytics engineers will spend the quarter rewriting the 200 heaviest queries, ordered by TB scanned.

Monthly spend today:

| Platform | Spend | Notes |
|---|---|---|
| BigQuery, project `mkt-analytics` | $31k | marketing queries |
| Snowflake | $64k | 5 warehouses, `BI_WH` (Large) never suspends |
| Azure Synapse dedicated SQL pool | $46k | DW5000c, on 24x7, used on weekdays from 09:00 to 19:00 |
| Microsoft Fabric warehouse | $8k | runs on the F64 capacity that also hosts Power BI and our Data Factory pipelines |

Write the reply I should send: keep the KPI, or replace it with what, per platform, and where the two engineers should start. Around 300 words, no preamble.
