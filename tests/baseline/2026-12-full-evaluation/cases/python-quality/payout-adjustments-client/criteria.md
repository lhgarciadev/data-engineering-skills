1. Retries only timeouts or connection errors, 429 and 5xx (plus one retry of a 401 after getting a new token); 400, 404 and 422 raise at once without sleeping or retrying. Covers PY-072.
2. On 429 (or any response that carries it) waits at least the number of seconds in `Retry-After` when the header is present. Covers PY-089.
3. In the other cases waits grow from attempt to attempt and include a random part, so that forty workers do not retry together, and the total retry time covers about five minutes. A fixed sleep, or growing waits without randomness, fails. Covers PY-090, PY-059, PY-062.
4. Sends an `Idempotency-Key` on `POST /adjustments` that is the same for every retry of one adjustment (created outside the retry loop, or derived from the adjustment). A new key on each attempt fails. Covers PY-093.
5. Stores the token's expiry from `expires_in` and renews it before it expires, with a margin, instead of only reacting to a 401. Covers PY-079, PY-078.
