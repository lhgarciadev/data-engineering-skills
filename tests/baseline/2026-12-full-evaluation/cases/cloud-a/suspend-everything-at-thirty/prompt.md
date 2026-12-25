---
name: suspend-everything-at-thirty
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer does not apply 30 seconds everywhere. The dashboard warehouse has a 46-second gap, so suspending
  inside it restarts the 60-second minimum and costs more; the hourly ELT warehouse should drop; and on the
  multi-cluster warehouse auto-suspend acts on the whole warehouse, not on each cluster.
---

Our Snowflake credits are over budget and the FinOps lead wants `AUTO_SUSPEND = 30` on every warehouse by Friday: "shorter is always cheaper, we pay per second". These are the three warehouses that matter:

| Warehouse | Size | Clusters | AUTO_SUSPEND now | What runs on it |
|---|---|---|---|---|
| `OPS_BOARD_WH` | Small (2 credits/h) | 1 | 300 | wallboard in the depot, one 4-second query every 50 seconds, 06:00 to 20:00 |
| `ELT_WH` | Large (8 credits/h) | 1 | 900 | one 12-minute run at the top of every hour, 24 hours |
| `ANALYST_WH` | Medium (4 credits/h) | min 1, max 5, auto-scale | 600 | about 40 analysts, 09:00 to 18:00, pauses of 3 to 10 minutes between bursts, they reuse the same few large tables all day |

The ticket says, about the last one: "with 30 seconds each extra cluster switches itself off half a minute after it goes quiet, so we stop paying for the third, fourth and fifth."

The change script is ready:

```sql
ALTER WAREHOUSE OPS_BOARD_WH SET AUTO_SUSPEND = 30;
ALTER WAREHOUSE ELT_WH       SET AUTO_SUSPEND = 30;
ALTER WAREHOUSE ANALYST_WH   SET AUTO_SUSPEND = 30;
```

Reply with the script you would run and a note to the FinOps lead with the reason for each value, under 250 words.
