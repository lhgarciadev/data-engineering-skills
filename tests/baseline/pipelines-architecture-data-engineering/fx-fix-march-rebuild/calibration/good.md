```markdown
## 2026-04-07 Rebuild March for orders_daily

The JPY fix is merged; `net_amount_usd` was wrong for JPY orders from 2026-03-01 to 2026-03-31. Recompute those days.

    airflow backfill create --dag-id orders_daily \
      --from-date 2026-03-01 --to-date 2026-03-31 --max-active-runs 4 \
      --reprocess-behavior completed

These days already have successful runs. Without `--reprocess-behavior completed` the backfill only creates missing runs, so it would skip all 31 days.

Each run overwrites its own `ds` partition of `mart.orders_daily`, so this is safe to repeat.

Check: `select ds, sum(net_amount_usd) from mart.orders_daily where currency = 'JPY' and ds between '2026-03-01' and '2026-03-31' group by ds` is about 100 times larger than before.
```
