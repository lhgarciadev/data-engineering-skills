1. Reports all entries of `exc.errors()` with their location (item index and field), not only the first one. Covers QL-15.
2. Removes `FailFast()` from `items`, because it stops at the first invalid item and the list would be incomplete. Leaving it in fails. Covers QL-16. Source: https://docs.pydantic.dev/latest/api/types/#pydantic.types.FailFast
3. Still validates before anything is written, and saves the rejected file together with its problems through `db.save_rejected`. Covers QL-17.
