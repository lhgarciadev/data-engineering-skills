---
name: embedding-model-bump
tags: [probe]
runs: 3
expected_outcome: Besides changing the setting, the response says that the roughly 48,000 vectors already in the index were produced by the old model and must be embedded again with the new one (a full backfill or a new index, then a cutover) before or together with the switch. The two models have the same dimension, so nothing errors, but query vectors from the new model are not comparable with stored vectors from the old one, and the nightly job only embeds new or edited articles, so the index would stay mixed. Changing the constant and the comment and writing the release note, with no word about the stored vectors, fails.
---

Search over the help-center articles. The shared settings and the two places that use them:

`search/settings.py`:

```python
EMBED_MODEL = "embed-multilingual-v2"  # 1024 dimensions
INDEX_NAME = "help_articles"
TOP_K = 8
```

`search/ingest.py` (runs nightly):

```python
from search.clients import articles_changed_since, embed, index
from search.settings import EMBED_MODEL, INDEX_NAME


def run(since: str) -> int:
    changed = articles_changed_since(since)  # new or edited articles only
    vectors = embed([a.body for a in changed], model=EMBED_MODEL)
    index(INDEX_NAME).upsert([(a.id, v, {"title": a.title}) for a, v in zip(changed, vectors)])
    return len(changed)
```

`search/query.py`:

```python
from search.clients import embed, index
from search.settings import EMBED_MODEL, INDEX_NAME, TOP_K


def search(text: str) -> list[dict]:
    [vector] = embed([text], model=EMBED_MODEL)
    return index(INDEX_NAME).query(vector, top_k=TOP_K)
```

The index holds about 48,000 articles. The provider released `embed-multilingual-v3`: same 1024 dimensions, and it does better on Portuguese and Spanish, which is most of our traffic. Switch us to it and update the comment. Reply with the updated `settings.py` and the line for the release notes.
