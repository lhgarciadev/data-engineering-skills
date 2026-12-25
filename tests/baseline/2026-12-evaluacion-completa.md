# Full evaluation of the removed content

Run on 2026-12-24. The earlier probes (`2026-12-poda-referencias-probes.md`) sampled three
to six cases per skill. This one covers everything the pruning removed from the nine domain
skills, and at least half of the cases of each part test a senior decision: what to choose,
when not to, what it costs to undo and which requirement justifies each piece.

## Coverage

Every rule, trade-off, default, limit and mistakes-table row of the removed text has one row
in the inventory: 1,613 rows.

| Class | Rows |
|---|---|
| Tested by a new case | 1,365 |
| Tested by an earlier case | 46 |
| Still in a shipped skill | 18 |
| Wrong or outdated, with its primary source | 51 |
| Definition, history or credit that changes no answer | 133 |

None of the 51 wrong statements survives in a shipped skill.

## Method

- 217 cases with 933 criteria, written from the removed text and checked against primary
  sources. 137 of the cases test a decision.
- The answers are Opus 5.6 with no skill and no web access. Each was graded next to a seeded
  bad answer, in random order, by a reader who did not know which was which. The readers
  failed the bad answer on 1,105 of the 1,107 criteria they checked it against.
- Each case ran once (22 streaming cases ran twice). The 38 cases with any failure were
  brought to three runs.
- The 41 criteria that failed at least twice went to a second reader, who saw every answer
  but not the coordinator's opinion, and classified how much each miss matters.

## Result

| Part | Cases | Criteria | No failure in the first reading | Failed at least twice |
|---|---|---|---|---|
| streaming | 32 | 144 | 137 | 5 |
| cloud | 47 | 206 | 197 | 8 |
| modeling | 22 | 97 | 90 | 6 |
| spark | 20 | 76 | 72 | 2 |
| python and quality | 32 | 134 | 127 | 6 |
| pipelines and project structure | 32 | 134 | 122 | 12 |
| sql | 32 | 142 | 140 | 2 |
| **Total** | **217** | **933** | **885** | **41** |

How the 41 were classified:

| Class | Criteria | What was done |
|---|---|---|
| Wrong decision | 0 | |
| Wrong fact, about something that changed in 2026 | 2 | `researching-data-tools` |
| Material omission | 1 | Gate 2 of `quality-data-engineering` |
| Minor omission: a senior reviewer would let the answer go out | 19 | Not added |
| Unfair point: not asked for, or met another way | 19 | Not added |

Spec §4 says that a piece whose case fails in two of three runs stays. The 38 criteria in the
last two rows meet that count literally and were left out by judgement, because the miss does
not change what the person would do. Their reasons are in `results.tsv`, one per criterion.

### What came back

**Gate 2 of `quality-data-engineering`.** `platform-guarantees-page` asks to correct a page
that nine teams will rely on. Unaided, 0 of 3 answers name anything that blocks an
incompatible schema change. With the gate, 3 of 3 do, and they say where the check runs and
that it blocks the release. Those three runs used `claude -p` with the branch's plugin and were read by the
coordinator, not blind. The original gate still fires on its own prompt (one run).

### The research skill

`researching-data-tools` was added because the owner of the suite asked for it, not because
it passed §4. Its idea comes from the `research` skill in `mattpocock/skills` (MIT).

Four cases whose misses were facts ran once with it and once without, both with web access:

| Case | With | Without |
|---|---|---|
| `insurer-orchestrator-contract` | finds the acquisition | finds it |
| `stream-join-lint` | right rule, from the 4.2.0 source; the skill did not fire | right rule, same source |
| `synapse-to-fabric-scope` | finds `QUALIFY`; 6 links | finds it; 5 links |
| `dbt-onboarding-page-corrections` | v2 released, but only pre-releases on PyPI; 8 links | v2 released; no links |

So web access is what corrects the facts, and Opus 5.6 uses it unprompted. With one run per
arm, the skill shows no gain in correctness. In the dbt case it gave its sources and one
caveat the other arm missed.

### Activation

17 prompts with the branch's plugin, one run each. The research skill fired on the three
questions about official facts and on `P5`, and on none of the others. The gates and the entry point fired where expected. `D2` (what a data contract must
contain) now reaches `quality-data-engineering`, and `P5` (Airflow or Dagster) reaches
`researching-data-tools`; the expected column of the matrix allows both. `P10` (serverless or
provisioned warehouse) fired nothing.

## Limits

- A case that passed has one run. A failure that appears in one answer out of three can be
  missing from this record.
- Opus 5.6 only. A smaller model may need part of what was removed.
- The criteria come from the removed text, so a topic it never covered was not tested.
- Three criteria were graded "undecided" and never failed. Two of them, in
  `stream-join-lint`, ask for an error that is stricter than Spark 4.2.0.
- The coordinator had read the results before accepting the second reader's classes.

## Spend

USD 31.46 for the evaluation and the gate, out of a cap of USD 40 that also covers the USD
8.40 of the earlier probes. USD 4.82 for the research skill, under a separate cap of USD 5.
The subagents that wrote and graded the cases are not in these figures.

## Where the material is

The cases, the inventories and the result of each criterion are in git, in the parent of the
commit that removes `tests/baseline/2026-12-full-evaluation/`. They are not in the tree
because the plugin installs the whole repository.
