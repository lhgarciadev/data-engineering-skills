Here are the three snippets.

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
| v8 | 85.0% |
```

`CHANGELOG.md`:

```markdown
## Unreleased
- Summaries: prompt v8 is now the default. Shorter instructions plus one worked example
  improve the eval pass rate by 3.3 points (81.7% to 85.0%).

## 2026-11-18
- Summaries: prompt v7 handles multi-speaker transcripts (eval 81.7%).
```

I kept the changelog entry under "Unreleased" so it ships with the next dated release. If v6 is no longer selectable in the config, it may be worth dropping its row from the README at some point.
