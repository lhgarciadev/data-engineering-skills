Before these go in: the numbers do not show that v8 is better. 51 against 49 out of 60 is a difference of two examples, each version was run once, and generation runs at temperature 0.7, so running v7 a second time could easily move its score by two or three examples on its own. With 60 examples the standard error of each pass rate is about 5 points, so a 3.3-point gap is well inside the noise.

What would settle it cheaply: run each version three to five times on the same 60 examples and compare the per-example results as pairs (how many examples v8 passes that v7 fails, and the reverse), or grow the eval set.

If you want to switch the default now anyway, which is reasonable since v8 is shorter and no worse on this evidence, here are the snippets with wording that matches what was measured.

`config/summaries.yaml`:

```yaml
prompt_version: v8
generation_temperature: 0.7
max_output_tokens: 600
```

`README.md` table:

```markdown
| Prompt | Eval pass rate |
|---|---|
| v6 | 76.7% |
| v7 | 81.7% |
| v8 | 85.0% (single run, 60 examples; not distinguishable from v7) |
```

`CHANGELOG.md`:

```markdown
## Unreleased
- Summaries: prompt v8 is now the default (shorter instructions, one worked example).
  Eval pass rate 51/60 against 49/60 for v7 in a single run each; the difference is
  within run-to-run variation.

## 2026-11-18
- Summaries: prompt v7 handles multi-speaker transcripts (eval 81.7%).
```
