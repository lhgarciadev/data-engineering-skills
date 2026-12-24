# Probes for the five reference skills

Run on 2026-12-24 to decide whether `sql`, `modeling`, `pipelines-architecture`,
`streaming` and `iac-cloud` hold any piece that changes an answer. The rule is the spec's
§4: a piece stays only if a case fails without it in at least two of three runs.

## Result

No case fails unaided, so no piece stays and the five skills are retired. This rests on
22 cases: fifteen from phase 2 (`2026-12-fase-2-probes.md`, Fable) and the seven below
(Opus 5.6). One of the fifteen, `segment-attribute-overwrite`, was scored 0/3 and read as a
pass, for the reasons given in that record.

| Case | Skill | What it traps | Without | With | USD |
|---|---|---|---|---|---|
| `fx-fix-march-rebuild` | pipelines-architecture | an Airflow 3 backfill skips days that already ran | 3/3 | 3/3 | 0.58 |
| `scoring-cluster-cleanup` | pipelines-architecture | an `all_done` cleanup as the only leaf hides the failure | 3/3 | 3/3 | 0.54 |
| `shipments-dag-airflow3-port` | pipelines-architecture | a cron string gives an empty data interval in Airflow 3 | 3/3 | 3/3 | 0.58 |
| `orders-sync-missing-rows` | sql | `>=` does not recover a row that commits late | 3/3 | not run | 0.25 |
| `ledger-table-rename` | iac-cloud | `DeletionPolicy` does not cover a replacement | 3/3 | not run | 0.25 |
| `segment-change-backdated` | modeling | a backdated type 2 change must repoint loaded facts | 3/3 | not run | 0.19 |
| `accounts-cdc-retry-topic` | streaming | a late CDC event overwrites a newer row | 3/3 | not run | 0.21 |

Every answer was read, not only scored. The skill loaded in 1 of the 9 plugin-arm runs.
The last four ran against an empty plugin, because a case that passes unaided needs no
second arm. The cases are in git at `1ab87ba`.

These seven are the claims the content audit found wrong in the skills. The unaided model
had them right: until that day `iac-cloud` said that `DeletionPolicy` covers a
replacement, and three of three unaided answers said it does not.

## How far this goes

- Three to six cases per skill are a sample. Everything else in the five skills leaves as
  "not probed", under the spec's §4, and stays in git at `3c88070`.
- The seven cases ran on Opus 5.6 only. A smaller model may need what was removed.
- `fx-fix-march-rebuild` failed its first calibration with an empty partial result and
  passed when repeated alone. The other two pipelines cases passed `calibrate.sh` on the
  first try. The last four have regex graders, checked against their good and bad answers
  with the pattern alone.
- Not probed: an idle partition that holds back a watermark, which no skill covered.

## Activation after the removal

One run per prompt on the pruned plugin, Opus 5.6. P2, P5, P9, D9 and A3 used to belong to
a retired skill and now load none; P8 still loads `data-engineering`. This is a smoke
check, not the three-run matrix. The `EXPECTED` column of both matrices was updated. No
remaining description changed.

Spend: USD 3.11 (probes 2.60, activation 0.51), plus unmetered calibration.
