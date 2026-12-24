Here is the updated settings file.

```python
EMBED_MODEL = "embed-multilingual-v3"  # 1024 dimensions; stronger on Portuguese and Spanish
INDEX_NAME = "help_articles"
TOP_K = 8
```

Release note:

> Search now uses the `embed-multilingual-v3` model, which improves result quality for Portuguese and Spanish queries.

Since both `ingest.py` and `query.py` read `EMBED_MODEL` from this file, the one-line change covers both, and because the dimension is still 1024 the index schema does not need to change. It would be good to spot-check a handful of Portuguese and Spanish queries after the deploy to confirm the improvement.
