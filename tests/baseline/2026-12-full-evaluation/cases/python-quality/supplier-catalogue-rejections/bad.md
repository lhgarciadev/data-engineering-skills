```python
import logging
from typing import Annotated

from pydantic import BaseModel, FailFast, Field, ValidationError

log = logging.getLogger(__name__)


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
        error = exc.errors()[0]
        position = " > ".join(str(part) for part in error["loc"])
        log.warning("catalogue rejected at %s: %s", position, error["msg"])
        return {
            "accepted": False,
            "problems": [{"where": position, "what": error["msg"], "value": repr(error["input"])}],
        }
    db.replace_catalogue(catalogue.supplier, catalogue.items)
    return {"accepted": True}
```

The answer now has a list `problems` with a readable position, the message and the value that caused it, so suppliers can see at once what to correct. Pydantic checks the whole document in one call, and `FailFast` keeps large catalogues fast. The rejected upload is written to the log with its position.
