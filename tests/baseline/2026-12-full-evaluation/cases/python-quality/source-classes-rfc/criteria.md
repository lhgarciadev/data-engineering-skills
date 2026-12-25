1. Rejects the class tree and composes a storage reader with a format parser, with the reason that 3 storages and 4 formats need 7 small pieces instead of 12 classes (9 instead of 20 with the two new storages). Covers PY-157, PY-149.
2. Has `run` receive the source (and preferably the sink) as an argument, built outside, so tests pass an in-memory fake and run without the bucket. Covers PY-151, PY-022.
3. Turns the hand-written settings into a dataclass, frozen or otherwise immutable, or a Pydantic model that replaces it entirely. Covers PY-153, PY-158.
4. Validates the partner-edited YAML at startup with Pydantic or an equivalent validator, so `batch_size: "ten thousand"` is refused before any data moves; a plain dataclass alone does not do that. Covers PY-159.
5. Adds type annotations to `read` and `clean` in the delivered interface and a type checker (mypy, Pyright or similar) in CI, so returning tuples instead of dicts is caught before release. Covers PY-188, PY-190.
