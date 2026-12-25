---
name: supplier-catalogue-rejections
tags: [probe]
runs: 2
expected_outcome: >-
  Returns every problem of every item by iterating over all errors, removes the setting that stops at the first bad item, and rejects the file at the entry before anything is written, keeping the original.
---

Suppliers upload their catalogue as JSON. Today they get the answer "first problem only" and have to upload again and again; one needed eleven attempts. They should get one list with everything that is wrong, item by item.

```python
from typing import Annotated

from pydantic import BaseModel, FailFast, Field, ValidationError


class Item(BaseModel):
    sku: str = Field(min_length=3)
    price_cents: int = Field(gt=0)
    currency: str = Field(pattern="^[A-Z]{3}$")


class Catalogue(BaseModel):
    supplier: str
    items: Annotated[list[Item], FailFast()]


def handle_upload(raw: bytes, db) -> dict:
    try:
        catalogue = Catalogue.model_validate_json(raw)
    except ValidationError as exc:
        first = exc.errors()[0]
        return {"accepted": False, "problem": f"{first['loc']}: {first['msg']}"}
    db.replace_catalogue(catalogue.supplier, catalogue.items)
    return {"accepted": True}
```

Pydantic is 2.11. A catalogue has up to 50,000 items. We also want to be able to look at a rejected file later when a supplier calls; `db.save_rejected(raw: bytes, problems: list[dict])` exists for that.

Please change it. Reply with the code.
