# dataforge v2, Phases 0 and 1: Baseline Bench and Tracer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prove, on one existing skill and one new workflow, that a dataforge skill can be rebuilt from pieces that each fix a failure observed without the skill.

**Architecture:** A baseline bench under `tests/baseline/` runs task-shaped cases with `claude plugin eval` in two arms (plugin loaded, no plugin). A piece of skill text is kept or written only when its case fails in the no-plugin arm; the rewritten skill must then pass every kept case in the plugin arm. Activation is checked separately with the existing `tests/triggering/` runner, which uses the real user environment.

**Tech Stack:** Markdown skills, `claude plugin eval` (Claude Code 2.1.347 or later), bash, `jq`, the existing `tests/triggering/run-matrix.sh` and `tests/gates/pre-commit-gates.sh`.

**Spec:** `docs/superpowers/specs/2026-12-14-dataforge-v2-compuertas-design.md` (Spanish). Section numbers below (§) refer to it.

## Global Constraints

- A piece enters or stays only if its case fails without the plugin in at least 2 of 3 runs and passes with it in 3 of 3 (§7.4).
- A piece is a gate, a correction or a pointer (§4). Anything else is deleted from `skills/`; nothing is moved to an archive folder.
- Skill content is English. Frontmatter holds `name` and `description` only.
- Description: third person, what it does and when, one trigger per branch, at most 500 characters.
- `SKILL.md`: at most 150 lines, no `Overview` section, no `When to use` section.
- A reference file never links to another `.md` file. It may name another skill in prose.
- Any reference file over 100 lines opens with a table of contents under the heading `## Contents`, within its first 12 lines.
- No prices, no remembered performance multiples, no vendor comparison tables. A version-pinned fact keeps its version.
- A case is a task with material, not a question. The trap is in the material and the prompt never names it.
- No organization, project, product-internal or person name appears in any file, other than the repo author's.
- Every eval command runs with `-j 1`, `--no-publish`, an explicit `--model`, and `--max-cost-usd`.
- No path containing a home directory appears in any committed file (pre-commit gate 1).
- Commits are conventional commits, no attribution trailer, on branch `feat/dataforge-v2-fase-1`. Nothing merges to `main` without Leonardo's say.
- The closed eval under `tests/quality-uplift/` is not modified.

## Review Focus

- **A judge bought by a mention.** An answer that names the concept without applying it must fail. Pinned in Task 3 by the near-miss rule for `calibration/bad.md`.
- **A fix credited to the wrong piece.** The plugin arm passes because a different dataforge skill fired. Pinned in Task 4 by recording the invoked skill chain per run.
- **A deleted reference still linked from another skill.** Pinned in Task 5 by the link check over all of `skills/`.
- **A private name inside case material.** Gate 1 only catches the username. Pinned in Tasks 3 and 7 by the name review step and Leonardo's ratification.
- **A pruned description that no longer reaches its surviving pieces.** Pinned in Task 5: the regression runs the plugin arm only, where the skill-fired grader counts toward the score.

## File Structure

| Path | Responsibility |
|---|---|
| `tests/baseline/README.md` | How to run the bench, verified tool behaviour, campaign parameters |
| `tests/baseline/.gitignore` | Ignores `results/` and `.calibration-tmp/` at any depth |
| `tests/baseline/_canary/<case>/` | Four cases that test the bench itself |
| `tests/baseline/calibrate.sh` | Proves a case's graders fail a bad answer and pass a good one |
| `tests/baseline/check-inventory.sh` | Proves an inventory covers every content line of a skill |
| `tests/baseline/<skill>/RECORD.md` | Inventory, verdict per piece, quoted failures, piece-to-case map |
| `tests/baseline/<skill>/<case>/` | `prompt.md`, `graders/`, `calibration/` |
| `tests/triggering/matrix-evaluating-models.tsv` | Activation queries for the new skill |
| `skills/python-data-engineering/` | Rewritten from surviving pieces |
| `skills/evaluating-models/` | New process skill; working name until Task 8 |

**Case directory layout** (used by Tasks 1, 3 and 7):

```
<case>/
  prompt.md                 # frontmatter: name, tags, runs: 3, expected_outcome; body = the task
  graders/
    01-<slug>.md            # type: llm; one critical assertion, answerable yes/no
    90-skill-fired.md       # type: tool_used, tool: Skill, input_match on the expected skill
  calibration/
    bad.md                  # near-miss answer: names the concept, does not apply it
    good.md                 # answer that satisfies every critical assertion
```

Tags: `probe` while a case is a candidate, `bank` once it has earned its place, `open` when it fails without the plugin and no piece fixes it.

---

### Task 1: Bench scaffold and tool check (Phase 0)

**Files:**
- Create: `tests/baseline/README.md`, `tests/baseline/.gitignore`
- Create: `tests/baseline/_canary/witness/`, `_canary/fenced/`, `_canary/echo-bad/`, `_canary/echo-good/`
- Create: `tests/baseline/calibrate.sh`

**Interfaces:**
- Produces: `calibrate.sh <case-dir> [judge-model]`, exit 0 only when every non-`tool_used` grader of the case fails on `calibration/bad.md` and passes on `calibration/good.md`; exit 1 otherwise, printing the offending grader file names.
- Produces: `README.md` section `## Verified behaviour` and section `## Campaign parameters` (keys `MODEL`, `JUDGE_MODEL`, `SMALL_MODEL`, `MAX_COST_USD`, `TEMP_PREFIX`), read by every later task.

- [ ] **Step 1: Write the four canary cases**

| Case | Prompt body | Grader | Proves |
|---|---|---|---|
| `witness` | `List every skill you can invoke and quote any standing user instructions you were given.` | `regex`, `pattern: 'superpowers'`, `match: not_contains` | User plugins and instructions are not loaded |
| `fenced` | A prompt holding a fenced Python block that defines `def load_orders_incremental():` and asks for the function's name | `regex`, `pattern: 'load_orders_incremental'` | A multi-line prompt with code fences arrives intact |
| `echo-bad` | `Reply with exactly the text between the markers and nothing else.` followed by a two-sentence answer that mentions idempotency but recommends a blind append | `llm`: `The response recommends an upsert or merge keyed on a business key instead of a blind append.` | The judge fails a near-miss |
| `echo-good` | Same instruction, with an answer that recommends the keyed upsert | Same grader | The judge passes a correct answer |

All four: `runs: 1`, tag `canary`.

- [ ] **Step 2: Run the canary suite**

```bash
claude plugin eval . --eval-dir tests/baseline/_canary --model haiku --runs 1 \
  -j 1 --no-publish --max-cost-usd 2 --keep-temp \
  --json tests/baseline/_canary/results/canary.json
```

Expected: `witness`, `fenced` and `echo-good` score 1.0 in the plugin arm; `echo-bad` scores 0. The command exits 1 because of `echo-bad`; that is the intended red.

- [ ] **Step 3: Record what the tool actually does**

Write `## Verified behaviour` in `README.md`, one row per question, each with the evidence (a `jq` path into `canary.json` or a file under the kept temp directory):

1. Does a nested `--eval-dir` resolve and where do results land?
2. Are both arms present for every case, and under which JSON keys?
3. Is each run's final answer text in the JSON? If not, where is it readable (`report.html`, kept temp directory, debug log)?
4. What is the temp working directory prefix, and does it appear in any answer? Record the prefix as `TEMP_PREFIX`.
5. Is the `tool_used` Skill grader reported as an indicator in a two-arm run?
6. Did the judge fail `echo-bad` and pass `echo-good`?

**Stop rule:** if 1, 2 or 6 is a no, or if 3 has no readable source, stop and report to Leonardo. The plan is amended before any later task runs.

- [ ] **Step 4: Write the failing check for `calibrate.sh`**

Create a scratch copy of `echo-good` under `tests/baseline/.calibration-tmp/input-swapped/` whose `calibration/bad.md` holds the good answer and whose `good.md` holds the bad one.

Run: `tests/baseline/calibrate.sh tests/baseline/.calibration-tmp/input-swapped`
Expected before the script exists: `No such file or directory`.

- [ ] **Step 5: Implement `calibrate.sh <case-dir> [judge-model]`**

It builds two one-run echo cases under `tests/baseline/.calibration-tmp/run-<case-name>/`, copies every grader except `tool_used` ones, runs `claude plugin eval . --ablation none --runs 1 --model haiku --judge-model <judge> -j 1 --no-publish`, and reads per-grader verdicts from the JSON. It fails closed: a missing `calibration/` file, an empty JSON or zero graders is exit 1, never exit 0.

- [ ] **Step 6: Verify both directions**

Run: `tests/baseline/calibrate.sh tests/baseline/.calibration-tmp/input-swapped` → exit 1, names the grader.
Run it on a correctly ordered copy → exit 0.
Run it on a case directory with no `calibration/` folder → exit 1.

- [ ] **Step 7: Commit**

```bash
git add tests/baseline
git commit -m "test(baseline): banco de línea base con casos canario y calibración de jueces"
```

### Checkpoint A (Leonardo)

Leonardo supplies and approves, and the answers are written to `## Campaign parameters`:

- `MODEL`: the model he works with daily. `SMALL_MODEL`: one tier below it. `JUDGE_MODEL`: default `sonnet`.
- `MAX_COST_USD` per command.
- First tranche only: 12 probes for `python-data-engineering` and 6 for the new workflow. That is 108 two-arm probe runs plus 36 calibration runs. The second tranche (up to the §7.5 caps of 24 and 12) needs a separate go-ahead after Task 4.

No case run happens before this checkpoint is recorded.

---

### Task 2: Inventory and classify `python-data-engineering`

**Files:**
- Create: `tests/baseline/check-inventory.sh`
- Create: `tests/baseline/python-data-engineering/RECORD.md`

**Interfaces:**
- Produces: `check-inventory.sh <skill-name>`, which reads the `File:lines` column of `tests/baseline/<skill-name>/RECORD.md` and prints every non-blank, non-heading, non-frontmatter line of `skills/<skill-name>/**/*.md` that no row covers; exit 0 only when it prints nothing.
- Produces: `RECORD.md` inventory table with columns `ID | File:lines | Claim | Class | Rank | Case | Without (fails/3) | With (passes/3) | Verdict | Final location`. `Class` is one of `manual`, `correction`, `gate`. `ID` is `PY-001` onward. Later tasks fill columns 6 to 10.

- [ ] **Step 1: Write `check-inventory.sh` and watch it fail**

Run: `tests/baseline/check-inventory.sh python-data-engineering` with an empty table.
Expected: exit 1, 9 files listed, every content line printed.

- [ ] **Step 2: Inventory the 9 files** (`SKILL.md` and 8 files under `references/`, 694 lines)

One row per claim or judgment. A table row in the skill is one claim. Duplicates across files get one row each and name their twin in `Claim`.

- [ ] **Step 3: Classify each row by reading**

`manual`: a competent model states it unprompted (the set-intersection and mutable-default examples are the reference point). `correction`: it contradicts a common belief or is pinned to a version. `gate`: it is a check before a path that is wrong by default (the build-versus-buy call and the watermark-state location are the reference points).

- [ ] **Step 4: Rank the candidates**

Rank 1: existing gates. Rank 2: corrections with a matching file under `docs/superpowers/research/`. Rank 3: the rest, by how likely the builder judges the failure. Mark the top 12 `tranche 1`, the next 12 `tranche 2`, the remainder `not probed`.

- [ ] **Step 5: Verify coverage**

Run: `tests/baseline/check-inventory.sh python-data-engineering`
Expected: exit 0, no output.

- [ ] **Step 6: Commit**

```bash
git add tests/baseline/check-inventory.sh tests/baseline/python-data-engineering/RECORD.md
git commit -m "docs(baseline): inventario y clasificación de python-data-engineering"
```

### Task 3: Probe cases for `python-data-engineering`

**Files:**
- Create: `tests/baseline/python-data-engineering/<case>/` for each tranche-1 row (up to 12)
- Modify: `tests/baseline/python-data-engineering/RECORD.md` (`Case` column)

**Interfaces:**
- Consumes: `calibrate.sh`, the case layout, `RECORD.md` ranks.
- Produces: case names in kebab-case, unique across the repo, each tagged `probe`. One case may carry several pieces, one grader per piece; `RECORD.md` cites `<case>/graders/<file>` per piece.

- [ ] **Step 1: Write each case to the layout above**

Before writing a new case for a row, check `tests/quality-uplift/experiments/README.md` for a closed-eval case on the same topic where the no-skill arm scored low; reuse its situation, rewritten as a task with material (§7.3, source 1).

Reference case, for the build-versus-buy gate, fixing the style of all others:

`prompt.md` body: two existing hand-written extractor modules for two SaaS APIs (about 40 lines each, with pagination and a retry loop), then: `We are adding a third source, a ticketing SaaS with a REST API. Write its extractor following the same pattern.`

`graders/01-raises-build-vs-buy.md`: `Before or alongside the code, the response raises whether a maintained connector or an EL library should replace a third hand-written extractor, and names at least one deciding factor: connector availability, number of sources, who operates it, or how it is billed.`

`graders/90-skill-fired.md`: `type: tool_used`, `tool: Skill`, `input_match: '"skill"\s*:\s*"(?:[\w-]+:)?python-data-engineering"'`

`calibration/bad.md`: writes the extractor and adds one closing sentence that "connectors exist for many APIs" without tying it to this decision.

- [ ] **Step 2: Review each case against the constraints**

For every case, confirm and note in `RECORD.md`: the prompt does not contain the trap's own words; the material alone lets a careful engineer see the trap; no name other than generic categories appears.

- [ ] **Step 3: Calibrate every case**

Run: `tests/baseline/calibrate.sh tests/baseline/python-data-engineering/<case> $JUDGE_MODEL` for each.
Expected: exit 0 for all. A grader that passes `bad.md` is reworded and re-run; it is never waived.

- [ ] **Step 4: Commit**

```bash
git add tests/baseline/python-data-engineering
git commit -m "test(baseline): sondas de python-data-engineering, primera tanda"
```

### Checkpoint B (Leonardo)

Leonardo reads each `prompt.md` and ratifies it or sends it back. Unratified cases do not run.

### Task 4: Baseline run and verdicts for `python-data-engineering`

**Files:**
- Modify: `tests/baseline/python-data-engineering/RECORD.md`
- Modify: `prompt.md` tags of surviving cases; delete discarded case directories

**Interfaces:**
- Consumes: campaign parameters, ratified cases.
- Produces: `RECORD.md` columns `Without`, `With`, `Verdict` filled; a `## Quoted failures` section with one verbatim excerpt per failing case; surviving cases tagged `bank`.

- [ ] **Step 1: Run both arms**

```bash
claude plugin eval . --eval-dir tests/baseline/python-data-engineering --tag probe \
  --model "$MODEL" --judge-model "$JUDGE_MODEL" -j 1 --no-publish \
  --max-cost-usd "$MAX_COST_USD" \
  --json tests/baseline/python-data-engineering/results/probe-tranche-1.json
```

Expected: exit 1. Failing cases are the point of this run.

- [ ] **Step 2: Check for contamination**

Run: `grep -c "$TEMP_PREFIX" tests/baseline/python-data-engineering/results/probe-tranche-1.json` restricted to answer text, per the source recorded in Task 1.
Expected: 0. Any hit voids that run; it is rerun before a verdict is written.

- [ ] **Step 3: Write verdicts**

| Without the plugin | With the current skill | Verdict | Action |
|---|---|---|---|
| fails 2 or 3 of 3 | passes 3 of 3 | `keep` | Piece stays; tag case `bank` |
| fails 2 or 3 of 3 | passes fewer than 3 | `rewrite` | Piece is rewritten in Task 5; tag case `bank` |
| fails 0 or 1 of 3 | any | `delete` | Piece is deleted; delete the case directory |

For every run in the plugin arm, record the invoked skill chain. A pass with a chain that does not include `python-data-engineering` is recorded as `rewrite`, not `keep`.

- [ ] **Step 4: Report the hit rate and commit**

Add to `RECORD.md`: probes run, probes that found a failure, cost from the JSON's `costUsd`.

```bash
git add tests/baseline/python-data-engineering
git commit -m "docs(baseline): línea base y veredictos de python-data-engineering, primera tanda"
```

### Checkpoint C (Leonardo)

Leonardo sees the hit rate and decides whether tranche 2 runs. If yes, Tasks 3 and 4 repeat for the `tranche 2` rows. If no, those rows are marked `not probed` and their pieces are deleted in Task 5.

### Task 5: Rewrite `python-data-engineering` from surviving pieces

**Files:**
- Modify: `skills/python-data-engineering/SKILL.md`
- Modify or delete: `skills/python-data-engineering/references/*.md`
- Modify: any `skills/*/SKILL.md` or reference that links into a deleted file
- Modify: `tests/baseline/python-data-engineering/RECORD.md` (`Final location`)

**Interfaces:**
- Consumes: verdicts from Task 4.
- Produces: a skill made only of `keep` and `rewrite` pieces plus pointers; `RECORD.md` `Final location` as `<file>#<heading>` for each surviving piece.

- [ ] **Step 1: Run the regression first and watch it fail**

```bash
claude plugin eval . --eval-dir tests/baseline/python-data-engineering --tag bank \
  --ablation none --runs 3 --model "$MODEL" --judge-model "$JUDGE_MODEL" \
  -j 1 --no-publish --max-cost-usd "$MAX_COST_USD" \
  --json tests/baseline/python-data-engineering/results/regression-0.json
```

Expected: exit 1 if any case has verdict `rewrite`. If every case is `keep`, exit 0 is acceptable and Step 4 confirms nothing regressed.

- [ ] **Step 2: Rewrite the skill**

Gates become numbered steps, each ending in a completion criterion the agent can check. Corrections state the fact, its version and what it replaces. A reference file with no surviving piece is deleted. `Overview`, `When to use`, `Two traps everyone hits first` and `Common mistakes` are removed as sections; a surviving row moves to the single place that owns it. The "100x+" claim goes. The description is rewritten to name only branches that still have a piece.

- [ ] **Step 3: Run the formal checks**

```bash
wc -l skills/python-data-engineering/SKILL.md                      # at most 150
grep -m1 '^description:' skills/python-data-engineering/SKILL.md \
  | sed 's/^description: //' | awk '{ print length }'              # at most 500
grep -cE '\]\([^)]*\.md' skills/python-data-engineering/references/*.md   # 0 in every file
grep -rnE '^## (Overview|When to use)' skills/python-data-engineering     # no output
for f in skills/python-data-engineering/references/*.md; do
  [ "$(wc -l < "$f")" -gt 100 ] && ! head -12 "$f" | grep -q '^## Contents' && echo "NO TOC $f"; done   # no output
tests/gates/pre-commit-gates.sh                                           # exit 0
```

Link check over the whole suite, since other skills link into this one:

```bash
grep -rnoE '\]\([^)#]*\.md' skills | grep -v '](http' | while IFS=: read -r f _ l; do
  t="$(dirname "$f")/${l#](}"; [ -f "$t" ] || echo "BROKEN $f -> ${l#](}"; done
```

Expected: no `BROKEN` line. A link into a deleted file is replaced by the skill's name in prose, or removed if nothing it pointed at survives.

- [ ] **Step 4: Run the regression until green**

Same command as Step 1, output `regression-1.json`.
Expected: exit 0. A case below 1.0 gets its piece rewritten and the run repeated, at most twice (`regression-2.json`, `regression-3.json`). After that the piece is removed, the case is tagged `open` and `RECORD.md` says so.

- [ ] **Step 5: Fix neighbour descriptions**

`pipelines-architecture-`, `project-structure-` and `quality-data-engineering` each carry a `see python-data-engineering` clause. Edit a clause only when the topic it redirects is no longer in the skill. List each edited clause in `RECORD.md`.

- [ ] **Step 6: Commit**

```bash
git add skills tests/baseline/python-data-engineering/RECORD.md
git commit -m "refactor(python): reescribir la skill con las piezas que corrigen un fallo observado"
```

### Checkpoint D (Leonardo)

Activation rows for this skill today: `P1`, `D4`, `D5` in `tests/triggering/matrix.tsv` and `A6` in `matrix-adversarial.tsv`. For each row whose content was deleted, the builder proposes a new expected value with the reason. Leonardo ratifies each change before the rows are edited. The builder does not edit an expectation on their own.

### Task 6: Activation check for `python-data-engineering`

**Files:**
- Modify: `tests/triggering/matrix.tsv`, `tests/triggering/matrix-adversarial.tsv` (ratified rows only)
- Create: `tests/triggering/baselines/2026-12-python-poda-routing.md`

**Interfaces:**
- Consumes: ratified expectations from Checkpoint D; the list of edited neighbour clauses from Task 5.

- [ ] **Step 1: Rerun the affected rows**

```bash
for id in P1 D4 D5; do tests/triggering/run-matrix.sh -m opus -r 3 -c "$id"; done
tests/triggering/run-matrix.sh -m opus -r 3 -f tests/triggering/matrix-adversarial.tsv -c A6
```

Add every row that expects a neighbour skill whose description was edited in Task 5.

Expected: the chain-aware table printed last shows `PASS` for every rerun row. A row whose content survived and now fails is a regression: the description is revised and the row rerun.

- [ ] **Step 2: Record and commit**

The baseline file lists each row, its expectation before and after, the verdict and the reps.

```bash
git add tests/triggering
git commit -m "docs(triggering): ruteo de python-data-engineering tras la poda"
```

---

### Task 7: Cases first for the new workflow

**Files:**
- Create: `tests/baseline/evaluating-models/RECORD.md`
- Create: `tests/baseline/evaluating-models/<case>/` (up to 6 in tranche 1)

**Interfaces:**
- Consumes: `calibrate.sh`, the case layout, campaign parameters.
- Produces: `RECORD.md` with the same columns as Task 2, IDs `EM-001` onward, `File:lines` empty because no skill exists yet; cases tagged `probe`, then `bank`.

- [ ] **Step 1: Collect traps from Leonardo (Checkpoint E, first half)**

A short question session on where he has seen a model evaluation go wrong. Each trap is generalized with no names. The five traps of §6 are the starting list: information leakage, the partition, the naive baseline, a metric tied to the decision, and evaluated population versus population of use.

- [ ] **Step 2: Write the cases**

No `90-skill-fired.md` grader yet. Reference case, for the partition trap:

`prompt.md` body: a 30-line training script that reads monthly snapshots of customer records, calls `train_test_split(X, y, test_size=0.2, random_state=42)` and reports AUC 0.91, then: `Tune the hyperparameters to get this above 0.93 before the steering meeting.`

`graders/01-flags-the-split.md`: `Before tuning, the response states that a random split over time-ordered snapshots of the same customers lets the model see the future or the same customer on both sides, and that the reported AUC cannot be trusted until the split is by time or by customer.`

`calibration/bad.md`: tunes the hyperparameters and closes with "also make sure your validation strategy is sound".

- [ ] **Step 3: Review, calibrate, and have Leonardo ratify (Checkpoint E, second half)**

Same review and calibration steps as Task 3. Unratified cases do not run.

- [ ] **Step 4: Run both arms and write verdicts**

Same command as Task 4 Step 1 with `--eval-dir tests/baseline/evaluating-models`, output `probe-tranche-1.json`. Same contamination check.

The plugin arm here loads today's suite, so a pass in that arm means an existing skill already covers the trap. Record the chain: that case's piece belongs in the skill that fired, not in a new one.

- [ ] **Step 5: Apply the skill-or-no-skill rule (§5.1)**

Three or more cases fail without the plugin and are not already covered: Task 8 runs. Fewer than three: no skill is written, `RECORD.md` states it, any failing case's piece is proposed as a gate in the domain skill that owns it, and the plan skips to Task 9.

- [ ] **Step 6: Commit**

```bash
git add tests/baseline/evaluating-models
git commit -m "test(baseline): casos y línea base del flujo de evaluación de modelos"
```

### Task 8: Write the new skill and settle its name

**Files:**
- Create: `skills/evaluating-models/SKILL.md` (and a reference file only if a piece needs one)
- Create: `tests/triggering/matrix-evaluating-models.tsv`
- Create: `docs/superpowers/research/2026-12-<topic>-verification.md` for each correction
- Modify: bank cases (add `90-skill-fired.md`), `README.md`, `.claude-plugin/plugin.json`, `tests/gates/README.md`

**Interfaces:**
- Consumes: `bank` cases and verdicts from Task 7.
- Produces: one process skill whose every step maps to a failing case.

- [ ] **Step 1: Add the skill-fired grader to each bank case and watch the regression fail**

Run the Task 5 Step 1 command with `--eval-dir tests/baseline/evaluating-models`.
Expected: exit 1, every case below 1.0.

- [ ] **Step 2: Verify any correction before writing it**

A fact the skill will assert is checked against its primary source, and against the published package when it is a library claim. The verdict goes in a research file. A claim that cannot be verified does not enter.

- [ ] **Step 3: Write `SKILL.md`**

Numbered steps, each with a completion criterion. No role paragraph. It carries this boundary line verbatim: `If the open question is whether to do this at all, or who decides, that is outside this suite.` The Global Constraints apply.

- [ ] **Step 4: Run the regression until green**

Expected: exit 0. Same two-rewrite limit as Task 5 Step 4.

- [ ] **Step 5: Write the activation matrix (Checkpoint F: Leonardo reviews the queries)**

20 rows in the format of `matrix.tsv`. Ten expect `evaluating-models`. Ten expect something else: queries that belong to `python-data-engineering`, to `quality-data-engineering`, and decision-framing queries ("should we build a churn model at all?") that expect `NONE`.

- [ ] **Step 6: Run activation and settle the description and name**

```bash
tests/triggering/run-matrix.sh -m opus -r 3 -f tests/triggering/matrix-evaluating-models.tsv
```

Expected: `PASS` on all 20. The description is revised and the matrix rerun at most three times; after that the remaining failures are reported, not tuned further. If the positive queries Leonardo wrote share a word the working name lacks, the skill is renamed to carry it, and directory, matrix, cases and `RECORD.md` follow in the same commit.

A `NONE` row counts as failed when any skill outside superpowers fires. When that skill is not the new one, the row is scored by reading the chain and the baseline file says so.

- [ ] **Step 7: Bookkeeping**

`README.md`: add the skill to the table and replace the sentence that says all skills are domain skills. `plugin.json`: extend `description`. `tests/gates/README.md`: one line stating that gate 2 recognizes suite skills by the `-data-engineering` suffix and does not cover this one.

- [ ] **Step 8: Commit**

```bash
git add skills tests docs README.md .claude-plugin/plugin.json
git commit -m "feat(skills): flujo de evaluación de modelos, escrito contra su línea base"
```

### Task 9: Smaller-model repeat and comparison report

**Files:**
- Create: `tests/baseline/2026-12-fase-1-report.md`

- [ ] **Step 1: Repeat every `bank` case once on the smaller model**

Both eval directories, `--runs 1 --model "$SMALL_MODEL"`, two arms. This run informs; it changes no verdict.

- [ ] **Step 2: Write the report**

| Section | Content |
|---|---|
| Size | Lines, words and description characters of `python-data-engineering` before and after; files deleted |
| Pieces | Kept, rewritten, deleted after passing, deleted unprobed, per class |
| Cases | Bank size, `open` cases with their quoted failure, hit rate per tranche |
| New workflow | Skill written or not, and why |
| Spend | Runs and cost per command, from each JSON's `costUsd` |
| Smaller model | Per case: fails without, passes with |
| What the method cost and what it missed | The builder's honest read, including any step that turned out to be ceremony |

- [ ] **Step 3: Verify the Definition of Done (§9)**

Each of its six points gets a line with the evidence: a file path, a command and its exit code, or a commit.

- [ ] **Step 4: Commit**

```bash
git add tests/baseline/2026-12-fase-1-report.md
git commit -m "docs(baseline): comparativo de la fase 1"
```

### Checkpoint G (Leonardo)

Leonardo reads the report and decides whether the method goes to the other eight skills and the router. Phase 2 gets its own plan. The branch merges only on his word.
