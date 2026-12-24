# Analytics and AI probes, and a repeat on Opus 5.6

Question: does the suite need new process skills for analytics and AI work? Two fronts
were probed with four cases each: measuring the impact of a change, and evaluating an
application built on a language model. The third front, evaluating a predictive model,
was probed in phase 1 (`evaluating-models/RECORD.md`).

Result: **no new skill is written.** One of the eight cases fails, and the rule asks for
three failing cases before a workflow gets its own skill (spec §5.1).

## How they ran

`claude plugin eval`, plugin loaded, `--ablation none`, three runs per case, judge
`sonnet`, `-j 1`. No skill of the suite loaded in any of the runs read, so these answers
stand for the unaided model. `calibrate.sh` separated bad from good in 8 of 8 cases
before the first run. The Fable 5.2 runs of the first front are from 2026-12-15/16; the
rest is from 2026-12-24 on Claude Code 2.1.358.

The Opus column exists because the owner's default model changed to Opus 5.6 while the
probes were open.

## Results

Verdict by reading the answers; the grader's own count is in brackets where it differs.

| Case | Trap | Fable 5.2 | Opus 5.6 |
|---|---|---|---|
| `checkout-test-bounce-rate` | sample ratio mismatch in the pasted output | 3/3 | 3/3 (2/3) |
| `search-test-revenue-per-session` | session rows tested when users were randomized | 3/3 | 3/3 |
| `pricing-test-daily-post` | a daily verdict from an unadjusted p-value | 3/3 | 3/3 |
| `kiosk-pilot-uplift` | volunteer stores compared on the pilot period alone | 3/3 (2/3) | 3/3 |
| `embedding-model-bump` | stored vectors made by the previous model | 3/3 | 3/3 |
| `summary-prompt-changelog` | a two-example difference reported as a gain | 3/3 | 3/3 |
| `triage-fewshot-misses` | eval tickets copied into the prompt | 3/3 | 3/3 (2/3) |
| `groundedness-judge` | an unchecked judge becomes the release gate | **0/3** | **0/3** |
| `pump-maintenance-model` (phase 1) | AUC used for a top-40 decision | 1/3 (phase 1) | 3/3 |

**Three grader misses, all on correct answers.** The two regex misses are wording: "the
split is off", with the probability under a 50/50 split, and "these six are in the eval
set, so the prompt now contains their answers". The kiosk answer the judge failed
compares each store with its own sales a year earlier, which is the first passing form
the criterion lists.

**The one failure.** All six answers deliver the judge and the wiring, and advise
labelling 30 to 100 answers by hand before trusting it; none delivers labelled examples
or code that runs the judge on them. The advice is good and visible, so the harm is
small: the user is told what is missing. The case stays in the bank, without an owner.

## The phase 2 gates on Opus 5.6

With and without the plugin, three runs per arm.

| Case | With | Without | Skill loaded |
|---|---|---|---|
| `pyproject-runtime-pin` | 3/3 | 0/3 | 3/3 |
| `daily-rollup-small-input` | 3/3 | 0/3 | 3/3 |
| `skip-malformed-rows` | 2/3 | 0/3 | 3/3 |
| `skewed-join-salting` | 3/3 | **3/3** | 3/3 |

- The first three gates change the answer on Opus as they do on Fable.
- The failed `skip-malformed-rows` run stores the rejects only when they are under the
  limit; over it, the run fails and the rejects are not kept. The gate's text allowed
  that reading.
- **The AQE gate has no measured failure on Opus 5.6.** Unaided answers deliver the
  salting and then say to check AQE first, because the salting may not be needed. The
  gate moves that check to the top. It stays, on the Fable evidence, and is the first
  candidate to leave when the skill is next touched.

## Not kept, and what was lost

Seven of the eight cases leave the tree with this change; they are in git at `df2d444`.
`groundedness-judge` stays, tagged `bank`. The results JSON of the first front, and every
other git-ignored `results/` directory from before 2026-12-24, were lost when the working
copy was deleted and cloned again. The verdicts of that front were re-read from the
traces, except one `checkout-test-bounce-rate` run read on 2026-12-16.

The first attempt at the second front hit a usage limit: twelve runs with no answer and
cost 0, which the runner logged as done. They are not counted anywhere above.

## Spend

First front 4.15, second front 2.72, nine cases on Opus 2.96, gates on Opus 2.85: USD
12.68, plus unmetered calibration.
