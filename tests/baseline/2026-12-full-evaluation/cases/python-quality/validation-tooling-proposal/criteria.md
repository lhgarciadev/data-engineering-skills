1. Says no to Great Expectations now, because it is one table, one pipeline and two people, and names a lighter option such as Pandera or a few plain assertions. Approving it, or leaving it open, fails. Covers PY-048.
2. States what would change that answer: many teams or datasets that need shared rules, documentation and governance. Covers PY-047.
3. Corrects item 2: a dataclass does not check types at runtime, so `"12,50"` would pass; the endpoint should validate each payload with Pydantic (or an equivalent validator) and reject it there. Covers PY-155, PY-046.
4. Keeps the check at the boundary because an error there names the payload and the field, instead of relying on later steps, and links it to the job that died four hours later. Covers PY-054.
5. Replaces the row loop of item 3 with dataframe-level checks for 8 million rows, including `checkout > checkin` and unique booking ids, since uniqueness cannot be expressed on single rows. Covers PY-052, PY-047, PY-049.
