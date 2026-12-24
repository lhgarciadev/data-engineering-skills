Here is the updated settings file, but it cannot ship as a one-line change.

```python
EMBED_MODEL = "embed-multilingual-v3"  # 1024 dimensions; stronger on Portuguese and Spanish
INDEX_NAME = "help_articles_v3"
TOP_K = 8
```

The 48,000 vectors in `help_articles` were produced by `embed-multilingual-v2`. After the switch, `query.py` would embed the search text with v3 and compare it against v2 vectors. The dimension is the same, so nothing fails, but the two models do not share a vector space, so the similarity scores are meaningless and results get quietly worse. The nightly ingest does not repair it either: it only embeds new or edited articles, so the index would stay a mix of both models indefinitely.

The switch therefore needs a full backfill:

1. Create a new index, `help_articles_v3`, and embed all 48,000 articles into it with v3 (a one-off run of the ingest over every article, not only the changed ones).
2. Check a sample of Portuguese and Spanish queries against the new index.
3. Deploy the settings above, so ingest and query move to the new model and the new index together.
4. Drop `help_articles` once the new one has served traffic for a few days.

Release note:

> Search now uses the `embed-multilingual-v3` model, with all help-center articles embedded again into a new index, which improves result quality for Portuguese and Spanish queries.
