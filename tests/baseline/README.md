# Baseline bench

Cases and tooling that measure what the `dataforge` skills change in an answer.
Everything here runs through `claude plugin eval`: Claude Code 2.1.347 for every
probe and regression, 2.1.348 for the smaller-model repeat (`.claudeVersion` of each
results JSON) and for the calibration re-check after the `calibrate.sh` fix.

Layout, one directory per case:

```
<case>/
  prompt.md        # frontmatter: name, tags, runs, expected_outcome; body = the task
  graders/         # one grader per file: frontmatter `type` plus type options
  calibration/     # bad.md (near-miss) and good.md, consumed by calibrate.sh
```

Tooling: `canary/` holds four cases that test the instrument itself.
`calibrate.sh <case-dir> [judge-model]` proves a case's graders fail
`calibration/bad.md` and pass `calibration/good.md` (exit 0 only then, exit 1 on
anything missing, empty, unparsable or unmeasured). An `llm` grader's result is
measured only when it carries judge votes (`judgeVotes`, a non-empty array) and its
`evidence` contains that side's calibration text, whitespace normalised. A judge call
that throws comes back as `passed: false` with neither, so on the bad side it is
exit 1, not the expected FAIL; so is an echo that mangled the calibration text.
Knobs: `CAL_MODEL` (echo model, default `haiku`), `CAL_KEEP=1` (keep
`calibration-run/`), `MAX_COST_USD` (default 2), and `CAL_RESULTS=<results.json>`,
which grades that file instead of running the eval, so the verdict logic can be
shown failing on a hand-built result without a paid run.

`check-inventory.sh <skill-name>` proves the `File:lines` column of
`<skill-name>/RECORD.md` covers every content line of `skills/<skill-name>/` (exit 0
only then). The python inventory describes `skills/python-data-engineering/` at
commit `5a25e8f` (the same content as `2fb5fac`), before the rewrite, so on the
rewritten tree it exits 1 by construction (`PY-018: range 46-53 runs past the end of
SKILL.md (46 lines)`). To run it against the tree it describes, from the repo root:

```bash
git worktree add --detach ../inventory-tree 5a25e8f
cp tests/baseline/python-data-engineering/RECORD.md ../inventory-tree/tests/baseline/python-data-engineering/
../inventory-tree/tests/baseline/check-inventory.sh python-data-engineering   # exit 0
git worktree remove --force ../inventory-tree
```

## Verified behaviour

Observed on the canary suite, run with:

```bash
claude plugin eval . --eval-dir tests/baseline/canary --model haiku --runs 1 \
  -j 1 --no-publish --max-cost-usd 2 --keep-temp --trust-plugin \
  --json tests/baseline/canary/results/canary.json
```

`results/` is gitignored, so each row quotes the observed value. Exit code 1,
cost about USD 0.015, `partial: false`. Scores: `witness`, `fenced`,
`echo-good` = 1.0, `echo-bad` = 0 (the intended red).

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Does a nested `--eval-dir` resolve, and where do results land? | Yes, with one difference from the plan: each path component must start with a letter or digit, so `_canary` is refused (`--eval-dir must use plain directory names (a letter or digit first, then letters, digits, . _ - @ +); "_canary" is not`). The suite lives in `canary/`. Results land in `<eval-dir>/results/<timestamp>/` (`aggregate-result.json`, `report.html`) and also at the `--json` path. | `Wrote tests/baseline/canary/results/canary.json`; `jq '.cases \| length'` = `4` |
| 2 | Are both arms present for every case, and under which keys? | Yes. Ablation defaults to with-without when the target is a path that resolves a plugin. | `jq '.cases[].arms \| keys'` = `["with","without"]` for all four; per case `.aggregates` carries `score`, `scoreWithout`, `delta` (all `delta` = 0 here) |
| 3 | Is each run's final answer text in the JSON? | Partly. Only `llm` graders carry it, in `.cases[].arms.with[0].graders[0].evidence`. `regex` graders do not. For every run the final text is readable in the kept trace: `jq -r 'select(.type=="result") \| .result'` on the file at `.cases[].arms.<arm>[0].tracePath` (that path is under the kept temp dir and is not sealed). | `echo-bad` evidence: `<<<BEGIN\nIdempotency matters ... rely on the scheduler to avoid duplicates.\nEND>>>`; `fenced` trace result: `load_orders_incremental` |
| 4 | Temp working directory prefix, and does it appear in answers? | `/tmp/claude-eval-<6 random chars>/`; the agent's cwd is `<prefix>/home/cwd`. It did not appear in any of the 8 final answers. `--keep-temp` seals `home/` and `tmp/` (mode 000) and the directory is read-only; `out/trace.jsonl` stays readable. | `init` event: `"cwd":"/tmp/claude-eval-rXeEnS/home/cwd"`; `grep -c claude-eval` over the 8 final answers = 0 |
| 5 | Is the `tool_used` Skill grader an indicator in a two-arm run? | Yes. It is reported only in the with-arm, `scored: false`, `withOnly: true`, and is not in the without-arm at all. | `fenced` `90-skill-fired`: `{"passed":false,"explanation":"Skill called 0x (expected 1..∞)","withOnly":true,"scored":false}`; score stays 1.0 |
| 6 | Did the judge fail `echo-bad` and pass `echo-good`? | Yes, with the default judge (haiku), 3 of 3 votes each. | `echo-bad`: `"judge votes: FAIL FAIL FAIL"`, `passed: false`; `echo-good`: `passed: true` |

Other facts that later tasks rely on:

- `regex` supports `match: not_contains` natively, so `witness` uses
  `pattern: 'superpowers'` with `match: not_contains` (no lookahead needed).
  Its explanation reads `pattern absent as expected`.
- The runs are hermetic for user configuration, but the harness still ships its
  own built-in skills (for example `dataviz`, `code-review`, `loop`). The `witness`
  answer in the plugin arm lists the ten `dataforge:*` skills plus those built-ins;
  in the without arm only the built-ins. The `init` event lists them under `skills`.
- `--eval-dir` also rejects a leading dot, so `calibrate.sh` runs its scratch
  cases under `tests/baseline/calibration-run/` (gitignored, removed on exit unless
  `CAL_KEEP=1`), not under `.calibration-tmp/`.
- `--max-cost-usd` exits 2 when hit; a below-threshold case exits 1. `calibrate.sh`
  therefore reads the JSON, never the exit code, and requires `partial: false`.
- Passing an unknown `--judge-model` does not error: the `llm` grader just fails.
  `calibrate.sh` still exits 1 because the good answer then fails.
- `fenced` carries a `90-skill-fired` grader only to exercise row 5; it never fires
  there and is excluded from the score.

## Campaign parameters

Read by every later task. Approved at Checkpoint A on 2026-12-14.

```
MODEL=fable
SMALL_MODEL=opus
JUDGE_MODEL=sonnet
MAX_COST_USD=40
TEMP_PREFIX=/tmp/claude-eval-
```

First tranche: 12 probes for `python-data-engineering` and 6 for the new workflow.
`MAX_COST_USD` is an estimate until one probe has run on `MODEL`: a one-turn canary
run on `fable` cost about USD 0.16 per run, against about USD 0.002 on `haiku`.

Every eval command runs with `-j 1`, `--no-publish`, an explicit `--model` and
`--max-cost-usd`. Never raise `-j`: parallel runs exhaust memory on this machine.

## Commands as run

Every probe after the tranche-1 command that hit the usage limit ran as one command per
case, one at a time; the regression ran over the `bank` tag. Model, judge, ablation and
filters are what each results JSON records under `.suite`. `--keep-temp` shows in the
kept-directory lines of the python tranche-1 and regression `.out` files; the other
probes have no `.out`, and their skill chains were read from kept traces.
`--max-cost-usd` is the ceiling each `RECORD.md` states. `--trust-plugin` is recorded nowhere: without it the first run in this
directory stops to ask for confirmation, which these unattended runs could not answer.

Probe, python tranche 1 (`--max-cost-usd 40`). Tranche 2 and the evaluating-models
probes add `--tag probe` and use `--max-cost-usd 5`; their JSON is
`python-data-engineering/results/probe-t2-<case>.json` and
`evaluating-models/results/probe-t1-<case>.json`.

```bash
claude plugin eval . --eval-dir tests/baseline/python-data-engineering --case <case> \
  --model fable --judge-model sonnet -j 1 --no-publish --max-cost-usd 40 \
  --keep-temp --trust-plugin \
  --json tests/baseline/python-data-engineering/results/probe-t1-<case>.json
```

Regression, `<n>` = 0 (skill before), 1 (rewritten), 2 (fix round). The JSON cannot
tell `--runs 3` from the bank cases' own `runs: 3`; the result is the same.

```bash
claude plugin eval . --eval-dir tests/baseline/python-data-engineering --tag bank \
  --ablation none --runs 3 --model fable --judge-model sonnet -j 1 --no-publish \
  --max-cost-usd 10 --keep-temp --trust-plugin \
  --json tests/baseline/python-data-engineering/results/regression-<n>.json
```
