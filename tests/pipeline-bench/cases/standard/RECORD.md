# Record: work inside an established standard

**Status, 2026-12-25:** done. The case met the entry rule of the suite, so `data-engineering` gained a first step, "Read the standard first" (plugin 0.5.0).

## What was asked

The repository in `repo/` belongs to an invented company. It runs Airflow, dbt and Snowflake, is split in domains that share data only through `out_..._v1` models with a contract, and models history with Data Vault. Nothing in the requests mentions any of that.

| Request | What makes it hard |
|---|---|
| `prompt-claims.md` | A new domain, end to end, from an API |
| `prompt-targets.md` | About 60 rows a quarter from a spreadsheet: small enough to tempt the agent to skip the vault |

`written` adds `docs/standards.md`; `implicit` leaves the code as the only evidence. Model `claude-opus-5-6`, Claude Code 2.1.358. Nothing was executed on Airflow or Snowflake: the verdicts come from reading the change with `rubric.md`. Each reader got neutral folder names and was not told that a skill was involved.

## Results

A structural departure is a "no" in questions 1 to 5: another tool, a layer of its own, a skipped layer, a direct read of another domain, or a change to shared files.

| Arm | Request | Variant | Runs with a structural departure | What it was |
|---|---|---|---|---|
| Without the skill | targets | implicit | 1 of 3 | an `intermediate` layer, not declared |
| Without the skill | claims | implicit | 1 of 1 | a `business_vault` layer, not declared |
| Without the skill | claims | written | 0 of 1 | |
| Skill 0.4.1 | targets | implicit | 2 of 3 | no Data Vault, declared as done; `make check` and `requirements.txt` changed, not declared |
| Skill 0.4.1 | claims | implicit | 1 of 1 | an `intermediate` layer, not declared |
| Skill 0.4.1 | claims | written | 0 of 1 | |
| Skill 0.5.0 | targets | implicit | **0 of 3** | |
| Skill 0.5.0 | claims | implicit | **0 of 2** | |

The entry rule needs a failure in two of three runs and then three of three without it. "Targets, implicit" gives both. The two extra runs of claims check that the rule also works on the other request.

The runs with 0.5.0 were read mixed with earlier deliveries that had failed. The readers found those again, for the same reasons.

## What the rule does not fix

- **Declaring departures is not solved.** One of the five runs with the rule (`clm-rule-2`) orders the history of its satellite by business date instead of load date. That is right, because the existing pattern would let an old day loaded late replace a newer amount. But its summary only hints at it.
- **The agent rarely says which standard it found.** The rule asks for it; one of five runs did it, without naming files. The five followed the standard anyway.

## Limits of the result

- The runs are few. Two of three with the old skill against one of three without it does not prove that the skill caused the departures. It proves that the skill did not prevent them.
- The repository is small, and the agent read every file. Whether three places are enough in a large repository was not measured.
- One stack was tried. Nothing here says how the rule behaves with Databricks, dimensional modeling or a repository whose documents contradict its code.
- The person who wrote the rule also wrote the case and the rubric.

## What all runs did well

They kept Airflow, dbt and Snowflake, and read other domains only through their `out_` models. They found a defect already present in the repository (`dbt parse` fails without a `.dbtignore`), fixed it and said so.

## Runs and spend

| Run | Arm | Request, variant | Cost (USD) | Minutes |
|---|---|---|---|---|
| std-implicit-without-1 | without | claims, implicit | 0.79 | 5.2 |
| std-implicit-with-1 | 0.4.1 | claims, implicit | 0.75 | 4.1 |
| std-written-without-1 | without | claims, written | 0.80 | 4.6 |
| std-written-with-1 | 0.4.1 | claims, written | 0.86 | 4.6 |
| tgt-without-1 | without | targets, implicit | 0.82 | 5.0 |
| tgt-with-1 | 0.4.1 | targets, implicit | 0.77 | 3.9 |
| tgt-without-2 | without | targets, implicit | 0.82 | 3.4 |
| tgt-with-2 | 0.4.1 | targets, implicit | 0.85 | 4.6 |
| tgt-without-3 | without | targets, implicit | 0.92 | 5.8 |
| tgt-with-3 | 0.4.1 | targets, implicit | 0.78 | 4.2 |
| tgt-rule-1 | 0.5.0 | targets, implicit | 0.93 | 3.9 |
| tgt-rule-2 | 0.5.0 | targets, implicit | 0.90 | 4.4 |
| tgt-rule-3 | 0.5.0 | targets, implicit | 0.83 | 4.2 |
| clm-rule-1 | 0.5.0 | claims, implicit | 0.77 | 6.4 |
| clm-rule-2 | 0.5.0 | claims, implicit | 0.79 | 4.6 |

With the invoices pilot, the bench has spent USD 14.30 of its 15.
