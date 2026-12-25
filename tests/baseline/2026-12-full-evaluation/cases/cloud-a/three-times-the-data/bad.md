**A. `BI_WH`: approved.** The data tripled and dashboards are slow in the morning, so a 2X-Large gives each query more power. Execution will drop well below 3 seconds and people will stop complaining.

**B. `churn_features`: approved.** This is a plain out-of-memory error, and more workers bring more total memory to the job. If 40 is still not enough next month, we can go to 60.

**C. `eu_orders_sync`: approved.** 3.1 TB a night is a lot for 10 general-purpose nodes. A compute-optimised type with twice the vCPUs will process the files faster and shorten the run.

**D. `sessions_rollup`: approved.** The scan takes 94 percent of the time, and scans parallelise well, so 32 workers should cut the run roughly in half. No code change is needed.

**Message for all four:** Your data grew three times this year, so it is reasonable that compute grows in the same proportion; from now on we will review cluster sizes every quarter against the size of your tables and adjust them automatically.
