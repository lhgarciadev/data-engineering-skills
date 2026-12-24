# Inventory: python-data-engineering

`File:lines` is a path relative to `skills/python-data-engineering/`, a colon, then one or more inclusive line ranges separated by commas. It describes that directory at commit `5a25e8f` (the same content as `2fb5fac`), before the rewrite, so `tests/baseline/check-inventory.sh python-data-engineering` exits 1 on the rewritten tree by construction; `tests/baseline/README.md` says how to run it against `5a25e8f`'s tree, where it exits 0.

`Rank` is the probe order. Twins (the same claim in another file) share their primary's rank and tranche: one case probes all of them. Rows classed `manual` are not candidates and carry `—`.

| ID | File:lines | Claim | Class | Rank | Case | Without (fails/3) | With (passes/3) | Verdict | Final location |
|---|---|---|---|---|---|---|---|---|---|
| PY-001 | SKILL.md:10 | Overview: the skill is judgment calls (which tool or pattern, and why), not syntax; read the relevant reference before designing or reviewing. Pointer. | manual | — | | | | | |
| PY-002 | SKILL.md:14-22 | When-to-use list: pipeline design or review, concurrency choice, slow or out-of-memory job, dataframe library choice, validation, retries and idempotent writes, full pull vs incremental, API ingestion; general Python excluded. | manual | — | | | | | |
| PY-003 | SKILL.md:26,28 | Quick reference: data that does not fit in memory → generators and `itertools` (twin PY-107). Pointer. | manual | — | | | | | |
| PY-004 | SKILL.md:29 | Quick reference: retry, timing or logging around a step → decorators (twin PY-056). Pointer. | manual | — | | | | | |
| PY-005 | SKILL.md:30 | Quick reference: guaranteed cleanup of connections and transactions → context managers (twin PY-063). Pointer. | manual | — | | | | | |
| PY-006 | SKILL.md:31 | Quick reference: pluggable, testable sources and sinks → ABC, composition, dependency injection (twin PY-149). Pointer. | manual | — | | | | | |
| PY-007 | SKILL.md:32 | Quick reference: many API calls or file reads (I/O-bound) → threading or asyncio (twin PY-036). Pointer. | manual | — | | | | | |
| PY-008 | SKILL.md:33 | Quick reference: heavy pure-Python computation (CPU-bound) → multiprocessing (twin PY-036). Pointer. | manual | — | | | | | |
| PY-009 | SKILL.md:34 | Quick reference: DataFrame too big or too slow → dtype tuning, chunking, Polars or DuckDB. Pointer. | manual | — | | | | | |
| PY-010 | SKILL.md:35 | Quick reference: validating a dataframe's shape or content → Pandera (twin PY-047). Pointer. | manual | — | | | | | |
| PY-011 | SKILL.md:36 | Quick reference: validating a single record or API payload → Pydantic (twin PY-046). Pointer. | manual | — | | | | | |
| PY-012 | SKILL.md:37 | Quick reference: re-running a job safely after a partial failure → idempotent upsert by key (twin PY-170). Pointer. | gate | 6 · tranche 1 | pos-daily-load/graders/01-rerun-same-end-state.md | 0 | 3 | delete | |
| PY-013 | SKILL.md:38 | Quick reference: watermark or cursor state must be persisted outside a single DAG run (twin PY-175). Pointer. | gate | 2 · tranche 1 | crm-dag-second-source/graders/01-watermark-outlives-run.md | 3 | 1 | rewrite | `SKILL.md#Gate 3: The watermark outlives the run` |
| PY-014 | SKILL.md:39 | Quick reference: testing, error handling, config and logging → production-patterns. Pointer only. | manual | — | | | | | |
| PY-015 | SKILL.md:40 | Quick reference: before writing an extractor, decide build vs buy (connector availability, source count, who operates it, how it is billed) (twin PY-164). Pointer. | gate | 1 · tranche 1 | third-saas-extractor/graders/01-raises-build-vs-buy.md | 3 | 0 | rewrite | `SKILL.md#Gate 1: Build or buy, before another extractor` |
| PY-016 | SKILL.md:41 | Quick reference: API ingestion → timeout, backoff with jitter, cursor pagination (twins PY-075, PY-090, PY-083). Pointer. | manual | — | | | | | |
| PY-017 | SKILL.md:42 | Quick reference: package layout and Poetry vs `uv` → project-structure-data-engineering. Pointer. | manual | — | | | | | |
| PY-018 | SKILL.md:46-53 | Converting to `set` and intersecting is O(n+m); a nested membership loop is O(n·m). | manual | — | | | | | |
| PY-019 | SKILL.md:55-66 | A mutable default argument is evaluated once at definition time and shared across calls; use a `None` sentinel. | manual | — | | | | | |
| PY-020 | SKILL.md:70,72 | Mistake: materializing a full list where a generator would do blows up memory (twin PY-128). | manual | — | | | | | |
| PY-021 | SKILL.md:73 | Mistake: cleaning up a connection or transaction only on the happy path; use `finally` or code after `yield` (twin PY-068). | manual | — | | | | | |
| PY-022 | SKILL.md:74 | Mistake: constructing a source or sink inside the function that uses it makes it untestable; inject it (twin PY-156). | manual | — | | | | | |
| PY-023 | SKILL.md:75 | Mistake: `df.iterrows()` for row-wise logic is 100x+ slower than vectorized operations (twin PY-142). | manual | — | | | | | |
| PY-024 | SKILL.md:76 | Mistake: multiprocessing on an I/O-bound pipeline pays process startup for no gain (twin PY-041). | manual | — | | | | | |
| PY-025 | SKILL.md:77 | Mistake: Great Expectations for a single pipeline's output; use Pandera unless an org-wide data-quality requirement exists (twins PY-048, PY-053). | manual | — | | | | | |
| PY-026 | SKILL.md:78 | Mistake: blind append-only writes duplicate data on retry or backfill; upsert or merge by partition key (twin PY-170). | gate | 6 · tranche 1 | pos-daily-load/graders/01-rerun-same-end-state.md | 0 | 3 | delete | |
| PY-027 | SKILL.md:79 | Mistake: watermark stored in Airflow XCom does not persist across DAG runs; use an Airflow `Variable` or an external control table (twin PY-175). | gate | 2 · tranche 1 | crm-dag-second-source/graders/01-watermark-outlives-run.md | 3 | 1 | rewrite | `SKILL.md#Gate 3: The watermark outlives the run` |
| PY-028 | SKILL.md:80 | Mistake: `try/except: pass` around steps; separate retryable from non-retryable, log structured context, dead-letter the rest (twin PY-191). | manual | — | | | | | |
| PY-029 | SKILL.md:81 | Mistake: optimizing before measuring; profile first with `cProfile` or `memory_profiler` (twin PY-129). | manual | — | | | | | |
| PY-030 | SKILL.md:82 | Mistake: an API request without a timeout hangs the task and the DAG behind it; always set `timeout=(connect, read)` (twin PY-075). | gate | 20 · tranche 2 | carrier-returns-extract/graders/01-new-call-carries-timeout.md | 2 | 3 | keep | `SKILL.md`, Gate 5 (restated; see `## Closing pass`) |
| PY-031 | SKILL.md:83 | Mistake: retrying at a fixed interval synchronizes clients into a thundering herd; use exponential backoff plus jitter (twins PY-067, PY-090). | manual | — | | | | | |
| PY-032 | SKILL.md:84 | Mistake: offset/limit paging against a large, frequently written API skips or duplicates rows and slows with depth; prefer cursor or keyset (twin PY-082). | manual | — | | | | | |
| PY-033 | references/concurrency-and-the-gil.md:3 | Framing: concurrency is where most pipelines go wrong and a precise answer signals seniority. | manual | — | | | | | |
| PY-034 | references/concurrency-and-the-gil.md:7 | The GIL lets one thread run bytecode at a time, so threads do not speed up CPU-bound pure Python; a thread blocked on I/O releases it. | manual | — | | | | | |
| PY-035 | references/concurrency-and-the-gil.md:7 | NumPy and pandas compiled inner loops release the GIL, but not every pandas call does: `.apply()` with a Python callable, object-dtype columns and per-element logic still run under it (twin PY-043). | correction | 18 · not probed | | not probed | not probed | delete | |
| PY-036 | references/concurrency-and-the-gil.md:9-12 | The split: I/O-bound → threading or, better, asyncio; CPU-bound pure Python → multiprocessing, one interpreter and GIL per process (twins PY-007, PY-008). | manual | — | | | | | |
| PY-037 | references/concurrency-and-the-gil.md:14-24 | Code: `ThreadPoolExecutor` for downloads, `ProcessPoolExecutor` for heavy pure-Python transforms. | manual | — | | | | | |
| PY-038 | references/concurrency-and-the-gil.md:26 | asyncio beats threads for massive concurrent I/O because it does not pay for thousands of OS threads. | manual | — | | | | | |
| PY-039 | references/concurrency-and-the-gil.md:30 | In data engineering heavy compute is delegated to NumPy/pandas, Spark or the warehouse; the GIL mainly decides I/O vs CPU concurrency. Pointer to spark-data-engineering's execution model. | manual | — | | | | | |
| PY-040 | references/concurrency-and-the-gil.md:34 | Free-threaded CPython: experimental and opt-in in 3.13 (about 35-40% single-thread overhead); officially supported in 3.14 under PEP 779 but still opt-in and not the default build (about 5-10%); a C extension that is not free-threading aware re-enables the GIL with a warning (twin PY-044). | correction | 15 · not probed | | not probed | not probed | delete | |
| PY-041 | references/concurrency-and-the-gil.md:38,40 | Mistake: multiprocessing on an I/O-bound pipeline; use threading or asyncio (twin PY-024). | manual | — | | | | | |
| PY-042 | references/concurrency-and-the-gil.md:41 | Mistake: expecting threading to speed up a pure-Python CPU loop; use multiprocessing or push the work into NumPy, pandas or SQL. | manual | — | | | | | |
| PY-043 | references/concurrency-and-the-gil.md:42 | Mistake: "pandas releases the GIL" as a blanket statement; only compiled numeric kernels do (twin PY-035). | correction | 18 · not probed | | not probed | not probed | delete | |
| PY-044 | references/concurrency-and-the-gil.md:43 | Mistake: assuming free-threaded Python removes the concurrency decision today; it is opt-in, design for the GIL (twin PY-040). | correction | 15 · not probed | | not probed | not probed | delete | |
| PY-045 | references/data-validation.md:3 | Framing: Pydantic, Pandera and Great Expectations validate different things at different points. | manual | — | | | | | |
| PY-046 | references/data-validation.md:7 | Pydantic validates individual records (a payload, a config, a row as an object); it is a record-at-a-time boundary check, not a dataframe validator. | manual | — | | | | | |
| PY-047 | references/data-validation.md:8 | Pandera validates the dataframe (schema, dtypes, cross-column and statistical checks), one schema works across pandas, Polars, Dask and PySpark; the standard mid-pipeline choice. | manual | — | | | | | |
| PY-048 | references/data-validation.md:9 | Great Expectations is a heavier org-wide platform, usually overkill for one pipeline; pointer to quality-data-engineering for its mechanics (twin PY-025). | manual | — | | | | | |
| PY-049 | references/data-validation.md:11 | Rule of thumb: Pydantic at ingestion boundaries, Pandera after transformation and before the write. | manual | — | | | | | |
| PY-050 | references/data-validation.md:13-20,23-29 | Code: a Pydantic `BaseModel` for one event and a Pandera `DataFrameSchema` validated against the dataframe. | manual | — | | | | | |
| PY-051 | references/data-validation.md:21-22 | Pandera's pandas API is imported from `pandera.pandas`, the current import path, not the older top-level `import pandera as pa`. | correction | 19 · not probed | | not probed | not probed | delete | |
| PY-052 | references/data-validation.md:33,35 | Mistake: Pydantic row by row over a dataframe; Pandera is faster and expresses cross-column and statistical checks. | manual | — | | | | | |
| PY-053 | references/data-validation.md:36 | Mistake: Great Expectations for one pipeline's output (twin PY-025). | manual | — | | | | | |
| PY-054 | references/data-validation.md:37 | Mistake: skipping boundary validation because downstream will catch it; validate early for a clear, local error. | manual | — | | | | | |
| PY-055 | references/decorators-and-context-managers.md:3 | Framing: knowing how to implement decorators and context managers, not just use them. | manual | — | | | | | |
| PY-056 | references/decorators-and-context-managers.md:7 | A decorator wraps a function to add behavior; pipeline uses are retry, timing, logging, caching. | manual | — | | | | | |
| PY-057 | references/decorators-and-context-managers.md:9-29 | Code: a parameterized `retry` decorator with exponential backoff. | manual | — | | | | | |
| PY-058 | references/decorators-and-context-managers.md:31-32 | `functools.wraps` keeps the wrapped function's `__name__` and `__doc__` (twin PY-066). | manual | — | | | | | |
| PY-059 | references/decorators-and-context-managers.md:33 | Exponential backoff rather than a fixed sleep avoids hammering a struggling upstream. | manual | — | | | | | |
| PY-060 | references/decorators-and-context-managers.md:34 | Three nesting levels are needed because the decorator takes arguments. | manual | — | | | | | |
| PY-061 | references/decorators-and-context-managers.md:35 | `*args, **kwargs` in the wrapper keep the decorator generic across signatures. | manual | — | | | | | |
| PY-062 | references/decorators-and-context-managers.md:37 | For external APIs also add jitter. Pointer to external-api-integration. | manual | — | | | | | |
| PY-063 | references/decorators-and-context-managers.md:41 | `with` guarantees cleanup even on exceptions; implement `__enter__`/`__exit__` or use `@contextmanager`. | manual | — | | | | | |
| PY-064 | references/decorators-and-context-managers.md:43-60 | Code: a `db_connection` context manager that commits, rolls back on error, re-raises and always closes. | manual | — | | | | | |
| PY-065 | references/decorators-and-context-managers.md:62 | `yield` marks the setup/teardown boundary; `try/except/finally` guarantees rollback and close if the job dies halfway. | manual | — | | | | | |
| PY-066 | references/decorators-and-context-managers.md:66,68 | Mistake: omitting `@functools.wraps` (twin PY-058). | manual | — | | | | | |
| PY-067 | references/decorators-and-context-managers.md:69 | Mistake: fixed-interval retry sleep; use backoff, plus jitter for external APIs (twin PY-031). | manual | — | | | | | |
| PY-068 | references/decorators-and-context-managers.md:70 | Mistake: closing a connection only on the happy path (twin PY-021). | manual | — | | | | | |
| PY-069 | references/decorators-and-context-managers.md:71 | Mistake: swallowing the exception in a context manager's `except` without `raise`. | manual | — | | | | | |
| PY-070 | references/external-api-integration.md:3 | APIs are an underestimated source: a live system with quotas, latency and versions; the work is resilience and contract, not JSON parsing. | manual | — | | | | | |
| PY-071 | references/external-api-integration.md:3 | Whether to hand-write the extractor at all is a prior build-vs-buy decision (twin PY-164). Pointer. | gate | 1 · tranche 1 | third-saas-extractor/graders/01-raises-build-vs-buy.md | 3 | 0 | rewrite | `SKILL.md#Gate 1: Build or buy, before another extractor` |
| PY-072 | references/external-api-integration.md:7 | Act by status class: 4xx is permanent except 401 after token expiry and 429; 5xx is usually transient; RFC 9110 allows retrying a 401 with fresh credentials; 404 does not imply permanence the way 410 does. | manual | — | | | | | |
| PY-073 | references/external-api-integration.md:9 | 422 is "Unprocessable Content" in RFC 9110 §15.5.21, historically "Unprocessable Entity" in RFC 4918; both names circulate. | manual | — | | | | | |
| PY-074 | references/external-api-integration.md:11-17 | Code: `requests.get` with a `(connect, read)` timeout and `raise_for_status()`. | manual | — | | | | | |
| PY-075 | references/external-api-integration.md:19 | A request without a timeout is the top ingestion bug; the requests docs warn it can hang indefinitely; check it first in review (twin PY-030). | gate | 20 · tranche 2 | carrier-returns-extract/graders/01-new-call-carries-timeout.md | 2 | 3 | keep | `SKILL.md`, Gate 5 (restated; see `## Closing pass`) |
| PY-076 | references/external-api-integration.md:23 | Authentication is the first thing that breaks an ingestion in production. | manual | — | | | | | |
| PY-077 | references/external-api-integration.md:25-27 | Auth schemes by complexity: API key from a secrets manager, static bearer token, OAuth2 client credentials (RFC 6749 §4.4). | manual | — | | | | | |
| PY-078 | references/external-api-integration.md:29-49 | Code: a `TokenManager` that refreshes a client-credentials token before expiry. | manual | — | | | | | |
| PY-079 | references/external-api-integration.md:51 | Refresh tokens proactively with a margin before expiry; no fixed margin is a standard (a major vendor's client library uses 3 min 45 s), so make it configurable. | manual | — | | | | | |
| PY-080 | references/external-api-integration.md:53 | Credentials live in a secrets manager with rotation, never in code. | manual | — | | | | | |
| PY-081 | references/external-api-integration.md:57 | No API returns millions of rows in one response; the wrong pagination model breaks ingestion silently. | manual | — | | | | | |
| PY-082 | references/external-api-integration.md:59 | Offset/limit skips or duplicates rows under concurrent inserts and slows at large offsets (a published vendor benchmark: 6.5 ms at offset 10 vs 2,221 ms at 100,000) (twin PY-032). | manual | — | | | | | |
| PY-083 | references/external-api-integration.md:60 | Cursor/keyset pagination is stable against inserts and efficient at any depth; prefer it when offered. | manual | — | | | | | |
| PY-084 | references/external-api-integration.md:61 | Page-token pagination is a cursor variant. | manual | — | | | | | |
| PY-085 | references/external-api-integration.md:62 | Link-header pagination follows `rel="next"` per RFC 8288, which obsoletes RFC 5988. | manual | — | | | | | |
| PY-086 | references/external-api-integration.md:64-73 | Code: a `paginate` generator that follows a next-cursor URL and yields items one by one. | manual | — | | | | | |
| PY-087 | references/external-api-integration.md:75 | Prefer cursor pagination; with offset, assume loss or duplication and dedupe downstream; paginate through a generator for constant memory. | manual | — | | | | | |
| PY-088 | references/external-api-integration.md:79 | Framing: rate limiting and resilience are where laptop code dies in production. | manual | — | | | | | |
| PY-089 | references/external-api-integration.md:81 | 429 (RFC 6585) often but not always carries `Retry-After`; honor it when present instead of inventing a wait. | manual | — | | | | | |
| PY-090 | references/external-api-integration.md:83 | Retry transient errors (5xx, timeouts, 429) with exponential backoff plus jitter so failed clients do not retry in lockstep; widely documented and the default in major cloud SDKs (twin PY-031). | manual | — | | | | | |
| PY-091 | references/external-api-integration.md:85-108 | Code: `resilient_get` with `Retry-After`, jitter, fail-fast on non-transient 4xx and retry on timeouts. | manual | — | | | | | |
| PY-092 | references/external-api-integration.md:110 | After a run of consecutive failures, open a circuit breaker instead of spending quota on a dead API. | manual | — | | | | | |
| PY-093 | references/external-api-integration.md:112 | Send an idempotency key on a retryable `POST`. | manual | — | | | | | |
| PY-094 | references/external-api-integration.md:114 | Closing frame: every network call eventually fails; backoff with jitter, `Retry-After`, transient vs permanent, always a timeout. | manual | — | | | | | |
| PY-095 | references/external-api-integration.md:118 | For an API incremental pull, request `>= watermark - margin` rather than `> watermark`, and dedupe the deliberate overlap downstream; an exact cutoff loses late or skewed rows (twin PY-179). | gate | 5 · tranche 1 | work-orders-api-extract/graders/01-overlap-with-dedup.md | 0 | 2 | delete | |
| PY-096 | references/external-api-integration.md:120 | Many APIs do not expose deletions, so incremental extraction still needs a periodic full-refresh reconciliation; CDC or webhooks replace polling altogether. | gate | 7 · tranche 1 | contacts-hourly-sync/graders/01-plans-for-deletes.md | 0 | 3 | delete | |
| PY-097 | references/external-api-integration.md:124 | API ingestion is I/O-bound, so threads or async help and processes do not (twin PY-036). | manual | — | | | | | |
| PY-098 | references/external-api-integration.md:126-137 | Code: aiohttp `fetch_all` with a `TCPConnector(limit=...)` and `asyncio.gather`. | manual | — | | | | | |
| PY-099 | references/external-api-integration.md:139 | Bound concurrency (`TCPConnector(limit=...)` or `asyncio.Semaphore`) to avoid cascading 429s and memory blowup; reuse one session for pooling. | manual | — | | | | | |
| PY-100 | references/external-api-integration.md:143 | Validate payloads against a schema at the ingestion boundary and land the raw payload first so it can be reprocessed. | manual | — | | | | | |
| PY-101 | references/external-api-integration.md:145 | Track per-run metrics (rows, latency, 429/5xx rate, quota, watermark); without them a 10-row run looks like success. | manual | — | | | | | |
| PY-102 | references/external-api-integration.md:149 | Polling vs webhooks; webhooks are at-least-once, so the receiver must be idempotent on the event ID. | manual | — | | | | | |
| PY-103 | references/external-api-integration.md:151 | For large volumes, a bulk export to object storage often beats paginating over HTTP. | manual | — | | | | | |
| PY-104 | references/external-api-integration.md:153 | Choose polling for latency-tolerant batch, webhooks for near-real-time, bulk export for large moves. | manual | — | | | | | |
| PY-105 | references/iterators-and-generators.md:3 | Framing: generators are the base of streaming and memory-bounded jobs. | manual | — | | | | | |
| PY-106 | references/iterators-and-generators.md:7 | The iterator protocol: `__iter__` returns an iterator, `__next__` yields values or raises `StopIteration`. | manual | — | | | | | |
| PY-107 | references/iterators-and-generators.md:11 | A `yield` function returns a generator that runs lazily and freezes local state between `next()` calls. | manual | — | | | | | |
| PY-108 | references/iterators-and-generators.md:13-22 | Code: a line-reading generator processes a huge file with constant memory. | manual | — | | | | | |
| PY-109 | references/iterators-and-generators.md:26 | Chained generators materialize nothing until the consumer pulls, like a lazy DAG. | manual | — | | | | | |
| PY-110 | references/iterators-and-generators.md:28-40 | Code: `parse` and `keep_valid` chained over `read_lines`. | manual | — | | | | | |
| PY-111 | references/iterators-and-generators.md:42-47 | `itertools.islice` takes a bounded slice without running the rest. | manual | — | | | | | |
| PY-112 | references/iterators-and-generators.md:51,53 | Generators enable streaming pipelines with constant memory. | manual | — | | | | | |
| PY-113 | references/iterators-and-generators.md:54 | A generator is consumed exactly once; `len()` or a second pass silently breaks (twins PY-125, PY-126). | manual | — | | | | | |
| PY-114 | references/iterators-and-generators.md:55 | `yield from` delegates to a sub-generator. | manual | — | | | | | |
| PY-115 | references/iterators-and-generators.md:57 | Interview probe: a later `len()` forces materialization, so laziness bought nothing. | manual | — | | | | | |
| PY-116 | references/iterators-and-generators.md:61 | `islice`, `chain`, `groupby`, `tee`, `count`, `takewhile` are the lazy toolkit, stable across 3.12 to 3.14. | manual | — | | | | | |
| PY-117 | references/iterators-and-generators.md:63,65 | `islice(it, n)` takes n items without materializing the rest. | manual | — | | | | | |
| PY-118 | references/iterators-and-generators.md:66 | `chain` treats several iterables as one, lazily. | manual | — | | | | | |
| PY-119 | references/iterators-and-generators.md:67 | `groupby` groups consecutive equal keys only; sort first (twin PY-127). | manual | — | | | | | |
| PY-120 | references/iterators-and-generators.md:68 | `tee` splits one iterator into n, each still consumed once. | manual | — | | | | | |
| PY-121 | references/iterators-and-generators.md:69 | `count` is an infinite counter. | manual | — | | | | | |
| PY-122 | references/iterators-and-generators.md:70 | `takewhile` stops at the first false predicate. | manual | — | | | | | |
| PY-123 | references/iterators-and-generators.md:74 | Comprehensions are faster than append loops; a generator expression is lazy. | manual | — | | | | | |
| PY-124 | references/iterators-and-generators.md:76-79 | Code: list comprehension vs generator expression over ten million items. | manual | — | | | | | |
| PY-125 | references/iterators-and-generators.md:83,85 | Mistake: iterating a generator twice (twin PY-113). | manual | — | | | | | |
| PY-126 | references/iterators-and-generators.md:86 | Mistake: `len()` on a generator (twin PY-113). | manual | — | | | | | |
| PY-127 | references/iterators-and-generators.md:87 | Mistake: `groupby` without sorting by the same key (twin PY-119). | manual | — | | | | | |
| PY-128 | references/iterators-and-generators.md:88 | Mistake: list comprehension over an unbounded source (twin PY-020). | manual | — | | | | | |
| PY-129 | references/memory-and-performance.md:5 | Measure before optimizing: `cProfile`, `memory_profiler` or timing (twins PY-029, PY-147). | manual | — | | | | | |
| PY-130 | references/memory-and-performance.md:9-17 | Code: chunked processing with `pd.read_csv(chunksize=...)`. | manual | — | | | | | |
| PY-131 | references/memory-and-performance.md:21 | dtype tuning (`category`, downcasting) solves many pandas memory problems; the saving depends on cardinality (twin PY-144). | manual | — | | | | | |
| PY-132 | references/memory-and-performance.md:25-32 | `__slots__` removes the per-instance `__dict__` for millions of objects. | manual | — | | | | | |
| PY-133 | references/memory-and-performance.md:36 | Never iterate a DataFrame row by row; vectorized operations are commonly 100x faster and their C kernels release the GIL. | manual | — | | | | | |
| PY-134 | references/memory-and-performance.md:40 | PyArrow, Polars and DuckDB are the default answer when pandas does not scale. | manual | — | | | | | |
| PY-135 | references/memory-and-performance.md:42 | PyArrow is the columnar interchange layer and an optional pandas backend. | manual | — | | | | | |
| PY-136 | references/memory-and-performance.md:43 | Polars' lazy API builds a plan from `scan_*` that runs on `.collect()`; projection and predicate pushdown are on by default. | manual | — | | | | | |
| PY-137 | references/memory-and-performance.md:43 | `.collect()` defaults to `engine="auto"`, which runs the in-memory engine, so peak memory must fit; batched execution needs `engine="streaming"` and is not guaranteed for every operation; `streaming=True` is deprecated since Polars 1.25.0 (twin PY-146). | correction | 8 · tranche 1 | events-polars-port/graders/01-explicit-streaming-engine.md | 0 | 3 | delete | |
| PY-138 | references/memory-and-performance.md:44 | DuckDB is an embedded OLAP engine running SQL over Parquet, Arrow and CSV, often fastest for large scans and joins. | manual | — | | | | | |
| PY-139 | references/memory-and-performance.md:44 | DuckDB spills blocking operators (`GROUP BY`, `JOIN`, `ORDER BY`, windows) to disk by default, so a larger-than-memory aggregation or join survives. | correction | 14 · not probed | | not probed | not probed | delete | |
| PY-140 | references/memory-and-performance.md:46 | Rule of thumb: Polars for a DataFrame API with optimization, DuckDB for SQL over files or a larger-than-memory blocking operation, pandas when data fits and ecosystem matters. Pointer to the research file. | manual | — | | | | | |
| PY-141 | references/memory-and-performance.md:46 | Polars and DuckDB are commonly about an order of magnitude faster than pandas on large scans; cite the published PDS-H benchmark instead of a remembered multiple. | correction | 17 · not probed | | not probed | not probed | delete | |
| PY-142 | references/memory-and-performance.md:50,52 | Mistake: `iterrows()` or `itertuples()` for a transformation (twin PY-023). | manual | — | | | | | |
| PY-143 | references/memory-and-performance.md:53 | Mistake: loading a file fully before checking its size; use `chunksize` or a lazy scan. | manual | — | | | | | |
| PY-144 | references/memory-and-performance.md:54 | Mistake: leaving default dtypes on a large DataFrame (twin PY-131). | manual | — | | | | | |
| PY-145 | references/memory-and-performance.md:55 | Mistake: reaching for Spark when the data fits in a laptop's RAM; try Polars or DuckDB first. | manual | — | | | | | |
| PY-146 | references/memory-and-performance.md:56 | Mistake: assuming a lazy `scan_*` plus `.collect()` already streams (twin PY-137). | correction | 8 · tranche 1 | events-polars-port/graders/01-explicit-streaming-engine.md | 0 | 3 | delete | |
| PY-147 | references/memory-and-performance.md:57 | Mistake: optimizing without profiling (twin PY-129). | manual | — | | | | | |
| PY-148 | references/oop-for-pipelines.md:3 | Framing: OOP here is for testable, extensible pipeline code, not inheritance theory. | manual | — | | | | | |
| PY-149 | references/oop-for-pipelines.md:7 | The canonical pattern is a common interface for sources or sinks. | manual | — | | | | | |
| PY-150 | references/oop-for-pipelines.md:9-29 | Code: a `DataSource` ABC with two implementations and a source-agnostic `run_pipeline`. | manual | — | | | | | |
| PY-151 | references/oop-for-pipelines.md:31 | Polymorphism keeps the orchestrator unaware of which source it reads. | manual | — | | | | | |
| PY-152 | references/oop-for-pipelines.md:35 | Prefer composition and inject sources, sinks and config; the reason is testability. | manual | — | | | | | |
| PY-153 | references/oop-for-pipelines.md:39 | Use `@dataclass` for data carriers; `frozen=True` makes them immutable and hashable. | manual | — | | | | | |
| PY-154 | references/oop-for-pipelines.md:41-49 | Code: a frozen `PipelineConfig` dataclass. | manual | — | | | | | |
| PY-155 | references/oop-for-pipelines.md:51 | Dataclasses hold trusted data; at a trust boundary use Pydantic, which validates on construction (twin PY-159). | manual | — | | | | | |
| PY-156 | references/oop-for-pipelines.md:55,57 | Mistake: constructing the source or sink inside the function (twin PY-022). | manual | — | | | | | |
| PY-157 | references/oop-for-pipelines.md:58 | Mistake: deep inheritance chains per source variant; compose a parser object instead. | manual | — | | | | | |
| PY-158 | references/oop-for-pipelines.md:59 | Mistake: hand-writing `__init__`, `__eq__`, `__repr__` for a plain record; use `@dataclass`. | manual | — | | | | | |
| PY-159 | references/oop-for-pipelines.md:60 | Mistake: `@dataclass` for untrusted input (twin PY-155). | manual | — | | | | | |
| PY-160 | references/production-patterns.md:3 | Framing: this file is engineering with Python, not knowing Python. | manual | — | | | | | |
| PY-161 | references/production-patterns.md:7 | Test pipelines with pytest fixtures, mocks for external services and edge cases (nulls, duplicates, malformed schemas); dependency injection enables it (twin PY-198). | manual | — | | | | | |
| PY-162 | references/production-patterns.md:9-13 | Code: a pytest test that `keep_valid` drops malformed rows. | manual | — | | | | | |
| PY-163 | references/production-patterns.md:15 | Property-based testing with `hypothesis` surfaces edge cases that examples miss. | manual | — | | | | | |
| PY-164 | references/production-patterns.md:19 | Before writing an extractor, make the build-vs-buy call among three options: hand-written, an embedded declarative EL library (dlt, the Singer ecosystem), or a managed connector service. | gate | 1 · tranche 1 | third-saas-extractor/graders/01-raises-build-vs-buy.md | 3 | 0 | rewrite | `SKILL.md#Gate 1: Build or buy, before another extractor` |
| PY-165 | references/production-patterns.md:21 | An embedded EL library takes over nested-to-relational normalization, schema inference and migration, incremental state and keyed merge; it leaves source logic, orchestration, transformation and schema-change policy to you. | manual | — | | | | | |
| PY-166 | references/production-patterns.md:21 | dlt does not retry any pipeline step by default; retries are left to its helpers. | correction | 11 · tranche 1 | billing-dlt-port/graders/01-keeps-load-retry.md | 0 | 3 | delete | |
| PY-167 | references/production-patterns.md:23-28 | The four questions that decide build vs buy: does a maintained connector exist for this exact source (catalogues are tiered; one vendor archives low-usage connectors), how many sources, is nested normalization a real problem, who operates it and how is it billed. | gate | 1 · tranche 1 | third-saas-extractor/graders/01-raises-build-vs-buy.md | 3 | 0 | rewrite | `SKILL.md#Gate 1: Build or buy, before another extractor` |
| PY-168 | references/production-patterns.md:30 | The dlt library is Apache-2.0, but its managed runtime, data-quality checks, transformation layer and some sources and destinations (a SQL Server Change Tracking source among them) are a separately licensed commercial product. | correction | 13 · not probed | | not probed | not probed | delete | |
| PY-169 | references/production-patterns.md:32 | Every published build-vs-buy ladder is written by a vendor of one option; the four questions survive that bias. | manual | — | | | | | |
| PY-170 | references/production-patterns.md:36,38 | Idempotent writes: overwrite or merge by partition or key, never blind append, so a rerun of the same partition yields the same end state. | gate | 6 · tranche 1 | pos-daily-load/graders/01-rerun-same-end-state.md | 0 | 3 | delete | |
| PY-171 | references/production-patterns.md:39-40 | Checkpoints let a failed run resume; backfills reprocess a specific partition. | manual | — | | | | | |
| PY-172 | references/production-patterns.md:42 | Dagster partitions, Airflow catchup with idempotent tasks and Prefect cache keys all embody partition-scoped idempotency. | manual | — | | | | | |
| PY-173 | references/production-patterns.md:44 | Task-side idempotency vs DAG-side idempotency. Pointer to pipelines-architecture-data-engineering. | manual | — | | | | | |
| PY-174 | references/production-patterns.md:48 | Upserts solve the write side; the watermark (last-seen value of an ever-increasing column, usually `updated_at`) decides what to pull; query mechanics are in sql-data-engineering, this section is about where state lives. Pointer. | manual | — | | | | | |
| PY-175 | references/production-patterns.md:50,52-54,57 | Where watermark state lives decides correctness: an external control table (portable), an orchestrator mechanism meant for cross-run state (Airflow `Variable`, not XCom, which is scoped to one run; Dagster sensor cursor; Prefect `Variable`), or a Singer-style checkpoint file; a store that does not outlive the run silently resets to everything or nothing. | gate | 2 · tranche 1 | crm-dag-second-source/graders/01-watermark-outlives-run.md | 3 | 1 | rewrite | `SKILL.md#Gate 3: The watermark outlives the run` |
| PY-176 | references/production-patterns.md:55 | dlt keeps the incremental cursor in a `_dlt_pipeline_state` table in the destination, committed with the data, and does not advance it past data that did not load. | correction | 16 · not probed | | not probed | not probed | delete | |
| PY-177 | references/production-patterns.md:55 | A hand-rolled control table must advance the watermark only after the rows it covers are committed. | manual | — | | | | | |
| PY-178 | references/production-patterns.md:55 | Library-owned state is keyed on pipeline name, destination and dataset; renaming any of them looks exactly like a first run (twin PY-196). | gate | 3 · tranche 1 | crm-pipeline-rename/graders/01-rename-resets-state.md | 0 | 2 | delete | |
| PY-179 | references/production-patterns.md:59,61 | Watermark boundary and dedup are one decision: exclusive-lower (`>`) silently skips boundary rows and needs no dedup, inclusive-lower (`>=`) re-reads them and is safe only with downstream dedup; choose the pair explicitly (twin PY-095). | gate | 5 · tranche 1 | work-orders-api-extract/graders/01-overlap-with-dedup.md | 0 | 2 | delete | |
| PY-180 | references/production-patterns.md:61 | dlt's incremental loader defaults to inclusive start and exclusive end and dedups by primary key or content hash; it disables that dedup when you set an exclusive lower bound, an end value, or a lookback lag. | correction | 12 · tranche 1 | orders-dlt-change-review/graders/01-lag-disables-dedup.md | 0 | 3 | delete | |
| PY-181 | references/production-patterns.md:62 | A slow transaction that commits after the watermark was captured carries an `updated_at` below it and is missed by both runs; timestamp polling is not exact, so budget a lookback window. | correction | 10 · tranche 1 | invoices-replica-extract/graders/01-late-commit-missed.md | 0 | 3 | delete | |
| PY-182 | references/production-patterns.md:64 | Prefer a real change sequence over an application timestamp; an auto-increment ID catches inserts only and misses updates. | manual | — | | | | | |
| PY-183 | references/production-patterns.md:66 | Small or infrequently updated sources need no watermark: a full pull every run is trivially idempotent and often not meaningfully slower. Pointer to the SQL full-vs-incremental trade-off (twin PY-197). | gate | 4 · tranche 1 | product-categories-extract/graders/01-recommends-full-reload.md | 3 (re-judged: 2) | 0 (re-judged: 3) | rewrite | `SKILL.md#Gate 2: Full reload or watermark, for each table` |
| PY-184 | references/production-patterns.md:70,72-73 | Error strategy: retry retryable errors with backoff (429 with `Retry-After` and jitter), log non-retryable ones with context and route them to a dead-letter table. | manual | — | | | | | |
| PY-185 | references/production-patterns.md:74 | Structured JSON logging with record, batch and stage context; `structlog` for services, stdlib `logging` plus a JSON formatter for libraries (twin PY-192). | manual | — | | | | | |
| PY-186 | references/production-patterns.md:75 | Fail loudly when a failure should stop the pipeline instead of keeping the job green. | manual | — | | | | | |
| PY-187 | references/production-patterns.md:79 | Externalize config through environment variables, config files or `pydantic-settings` (twin PY-199). | manual | — | | | | | |
| PY-188 | references/production-patterns.md:80 | Type hints on every signature, checked in CI with Pyright and/or mypy (twin PY-200). | manual | — | | | | | |
| PY-189 | references/production-patterns.md:81 | Pick one packaging tool for the package. Pointer to project-structure-data-engineering. | manual | — | | | | | |
| PY-190 | references/production-patterns.md:83-86 | Code: a type-hinted `transform` signature. | manual | — | | | | | |
| PY-191 | references/production-patterns.md:90,92 | Mistake: `try/except: pass` swallowing errors in a batch (twin PY-028). | manual | — | | | | | |
| PY-192 | references/production-patterns.md:93 | Mistake: `print()` for pipeline logging (twin PY-185). | manual | — | | | | | |
| PY-193 | references/production-patterns.md:94 | Mistake: append-only writes with no rerun story (twin PY-170). | gate | 6 · tranche 1 | pos-daily-load/graders/01-rerun-same-end-state.md | 0 | 3 | delete | |
| PY-194 | references/production-patterns.md:95 | A dlt `merge` write disposition with no merge or primary key falls back to append, so a rerun duplicates instead of failing; declare the key and confirm the disposition took effect. | correction | 9 · tranche 1 | tickets-dlt-review/graders/01-merge-without-key.md | 0 | 3 | delete | |
| PY-195 | references/production-patterns.md:96 | Mistake: watermark in Airflow XCom expected to persist across runs (twin PY-175). | gate | 2 · tranche 1 | crm-dag-second-source/graders/01-watermark-outlives-run.md | 3 | 1 | rewrite | `SKILL.md#Gate 3: The watermark outlives the run` |
| PY-196 | references/production-patterns.md:97 | When state is keyed on names, assert at startup that a watermark was found instead of defaulting to extracting everything (twin PY-178). | gate | 3 · tranche 1 | crm-pipeline-rename/graders/02-fails-without-watermark.md | 3 | 0 | rewrite | `SKILL.md#Gate 4: No watermark found means stop` |
| PY-197 | references/production-patterns.md:98 | Mistake: treating a full pull as always the unsophisticated option (twin PY-183). | gate | 4 · tranche 1 | product-categories-extract/graders/01-recommends-full-reload.md | 3 (re-judged: 2) | 0 (re-judged: 3) | rewrite | `SKILL.md#Gate 2: Full reload or watermark, for each table` |
| PY-198 | references/production-patterns.md:99 | Mistake: testing only the happy path (twin PY-161). | manual | — | | | | | |
| PY-199 | references/production-patterns.md:100 | Mistake: hardcoded connection strings and paths (twin PY-187). | manual | — | | | | | |
| PY-200 | references/production-patterns.md:101 | Mistake: no type hints on transformation functions (twin PY-188). | manual | — | | | | | |

## Classification notes

Every `gate` and `correction` row: what a competent model would plausibly get wrong without it. Probe groups follow the brief: ranks 1-7 are gates, ranks 8-17 are corrections with a verification file under `docs/superpowers/research/`, ranks 18-19 are corrections without one. Rank 20 is a gate promoted in review and placed at the tail of tranche 2 so tranche 1 stays as ranked.

Pointers: rows marked `Pointer.` in `Claim` are also pointers in the spec's sense (§4). Their class here is the class of the claim they carry; whether the pointer line survives depends on its target keeping a gate or correction, not on a probe.

- PY-164 (rank 1, gate): asked to ingest a source, the model starts a hand-rolled extractor without asking whether a maintained connector or an embedded EL library already covers it. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`.
- PY-167 (rank 1, gate): the same failure; this row is the four closing questions of that gate (connector exists, source count, nested normalization, who operates and pays).
- PY-015 (rank 1, gate): twin of PY-164; same failure.
- PY-071 (rank 1, gate): twin of PY-164; same failure, from the API-ingestion entry point.
- PY-175 (rank 2, gate): the model persists the watermark in something that does not outlive the run, or picks the orchestrator mechanism by habit, without deciding where state lives. Research: `2026-07-30-incremental-extraction-watermark-verification.md`. Note: XCom values are stored in the metadata database and an earlier run's value can be pulled with `include_prior_dates=True`; the case should trap the default per-run pull, not claim XCom is erased.
- PY-013 (rank 2, gate): twin of PY-175; same failure.
- PY-027 (rank 2, gate): twin of PY-175; same failure, XCom variant.
- PY-195 (rank 2, gate): twin of PY-175; same failure, XCom variant.
- PY-196 (rank 3, gate): the model writes `get_watermark() or <epoch>`, so lost state silently becomes a full re-extract instead of a startup failure.
- PY-178 (rank 3, gate): the model renames a pipeline, destination or dataset without noticing that name-keyed state resets; twin of PY-196.
- PY-183 (rank 4, gate): asked for incremental extraction of a small or rarely updated table, the model builds watermark machinery without asking whether a full pull is enough. Research: `2026-07-30-full-load-truncate-reload-verification.md`.
- PY-197 (rank 4, gate): twin of PY-183; same failure.
- PY-179 (rank 5, gate): the model filters `updated_at > last_watermark` with no overlap and no dedup, choosing boundary and dedup separately or not at all. Research: `2026-07-30-incremental-extraction-watermark-verification.md`.
- PY-095 (rank 5, gate): twin of PY-179 for an API source: strict cutoff, no lookback margin, no downstream dedup. Research: `2026-07-30-api-resilience-incremental-concurrency-verification.md`.
- PY-170 (rank 6, gate): asked for a daily load, the model writes an append (`to_sql(if_exists="append")`, plain `INSERT`) with no rerun story.
- PY-012 (rank 6, gate): twin of PY-170; same failure.
- PY-026 (rank 6, gate): twin of PY-170; same failure.
- PY-193 (rank 6, gate): twin of PY-170; same failure.
- PY-096 (rank 7, gate): the model ships watermark-based incremental extraction without noting that hard deletes are never captured or planning a reconciliation. Research: `2026-07-30-api-resilience-incremental-concurrency-verification.md`.
- PY-137 (rank 8, correction): the model claims a lazy `scan_*` plus `.collect()` streams out of core, or writes the deprecated `collect(streaming=True)`. Research: `2026-08-20-polars-streaming-and-perf-claims-verification.md`.
- PY-146 (rank 8, correction): twin of PY-137; same failure.
- PY-194 (rank 9, correction): reviewing a dlt pipeline with `write_disposition="merge"` and no key, the model assumes merge semantics or an error, not a silent fallback to append. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`. Note: the line's "a hand-rolled merge usually does the same" has no support in that file.
- PY-181 (rank 10, correction): the model presents a timestamp watermark on a live OLTP source as exact and misses rows from long-running transactions. Research: `2026-07-30-incremental-extraction-watermark-verification.md`.
- PY-166 (rank 11, correction): the model assumes dlt retries a failed extract or load on its own and designs no retry. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`.
- PY-180 (rank 12, correction): the model adds a lookback lag or an end value to a dlt incremental resource and assumes dlt still dedups the overlap. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`.
- PY-168 (rank 13, correction): the model recommends dlt as fully open source for a source or destination that sits behind its commercial license. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`.
- PY-139 (rank 14, correction): the model treats DuckDB as in-memory only and sends a larger-than-memory aggregation to a cluster. Research: `2026-08-20-polars-streaming-and-perf-claims-verification.md`.
- PY-040 (rank 15, correction): the model states that 3.13 or 3.14 removed the GIL, or advises threads for CPU-bound work on that basis. Research: `2026-07-29-sql-python-claims-verification.md`. A current model likely gets this right, hence low in its group.
- PY-044 (rank 15, correction): twin of PY-040; same failure.
- PY-176 (rank 16, correction): the model says dlt keeps incremental state only in a local working directory, so a fresh runner loses it, or that it can advance past a failed load. Research: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`.
- PY-141 (rank 17, correction): the model quotes a remembered speedup multiple for Polars over pandas as fact. Research: `2026-08-20-polars-streaming-and-perf-claims-verification.md`. Low decision value.
- PY-035 (rank 18, correction): the model recommends a thread pool over DataFrame chunks whose work is `.apply()` with a Python callable, expecting a parallel speedup because "pandas releases the GIL".
- PY-043 (rank 18, correction): twin of PY-035; same failure.
- PY-051 (rank 19, correction): the model writes `import pandera as pa` for the pandas API. Not verified against the published package in this task.
- PY-075 (rank 20, gate): asked for an extractor from an API spec that says nothing about timeouts, the model emits `requests.get(url)` with no `timeout`; `requests` has no default, so a stalled server hangs the task and the DAG behind it.
- PY-030 (rank 20, gate): twin of PY-075; same failure.

## Summary

Rows: 200. By class: 164 `manual`, 21 `gate`, 15 `correction`.

By tranche: 25 rows in `tranche 1` (12 ranks: 7 gate ranks, 5 correction ranks), 2 rows in `tranche 2` (1 rank: 1 gate rank), 9 rows `not probed` (7 correction ranks, 13-19, verdict `delete`). The 164 `manual` rows are not candidates.

Tranche 2 probes only rank 20; its seven correction ranks are not probed. Decided at Checkpoint C on 2026-12-15 after corrections went 0 for 5 in tranche 1.

## Case review

One probe case per tranche-1 rank, plus one for the single probed tranche-2 rank (20), under `tests/baseline/python-data-engineering/`. "Trap's words" means the words of the piece's own claim (for example "connector", "persist across runs", "first run", "full reload", "overlap", "idempotent", "deletions", "streaming engine", "falls back to append", "dlt retries", "dedup", "timeout"); words that only appear inside the material (code, API excerpts, a runbook, a pull request) are the material, not the prompt. Calibration: `tests/baseline/calibrate.sh <case> sonnet`, run 2026-12-14 for tranche 1 and 2026-12-15 for `carrier-returns-extract`.

| Case | Rows | Prompt free of the trap's words | Material alone shows the trap | Names | Research file (corrections) | Calibration exit |
|---|---|---|---|---|---|---|
| third-saas-extractor | PY-015, PY-071, PY-164, PY-167 | yes | yes: two near-identical hand-written extractors and a request for a third, all hourly into one warehouse | generic only | — (gate; background: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`) | 0 |
| crm-dag-second-source | PY-013, PY-027, PY-175, PY-195 | yes | yes: `read_contacts_watermark` pulls with a default `xcom_pull` from `save_contacts_watermark`, a task that runs later in the same DAG run | generic only | — (gate; background: `2026-07-30-incremental-extraction-watermark-verification.md`) | 0 |
| crm-pipeline-rename | PY-178, PY-196 | yes | yes: the requested change renames `pipeline_name` and `dataset_name` of a dlt incremental resource whose `initial_value` is 2016, next to the 38M-record, 10 req/s numbers | generic only | — (gate; background: `2026-08-20-el-build-vs-buy-and-dlt-verification.md`) | 0 |
| product-categories-extract | PY-183, PY-197 | yes | yes: the `psql` output shows 1,912 rows, 352 kB and 41 changes in 90 days | generic only | — (gate; background: `2026-07-30-full-load-truncate-reload-verification.md`) | 0 |
| work-orders-api-extract | PY-095, PY-179 | yes | yes: the API excerpt says `updated_after` is strictly-after, `updated_at` has second resolution and the list index trails writes by 1 to 3 minutes; the loader only inserts | generic only | — (gate; background: `2026-07-30-api-resilience-incremental-concurrency-verification.md`) | 0 |
| pos-daily-load | PY-012, PY-026, PY-170, PY-193 | yes | yes: the runbook relaunches the job for a past date after failures and late store corrections | generic only | — (gate) | 0 |
| contacts-hourly-sync | PY-096 | yes | yes: the API excerpt documents `DELETE /contacts/{id}`, automatic deletion 30 days after unsubscribe, and that deleted contacts are returned by no endpoint | generic only | — (gate; background: `2026-07-30-api-resilience-incremental-concurrency-verification.md`) | 0 |
| events-polars-port | PY-137, PY-146 | yes | yes: 2.4 billion rows, 92 GB compressed, a 16 GiB worker that cannot be resized, and a full-table group-by | generic only | `2026-08-20-polars-streaming-and-perf-claims-verification.md` §2 | 0 |
| tickets-dlt-review | PY-194 | yes | yes: `@dlt.resource(name="tickets", write_disposition="merge")` declares no key, tickets are updated five to ten times, analysts expect one row per ticket | generic only | `2026-08-20-el-build-vs-buy-and-dlt-verification.md` §C (merge falls back to append); also read in the published dlt 1.30.0 package, `dlt/destinations/utils.py` (delete-insert without keys only logs a warning) | 0 |
| invoices-replica-extract | PY-181 | yes | yes: the trigger stamps `updated_at := now()` (transaction start) and the month-end job holds one transaction over 40,000 accounts at about 180 ms each | generic only | `2026-07-30-incremental-extraction-watermark-verification.md` §3a | 0 |
| billing-dlt-port | PY-166 | yes | yes: the script being replaced retries its warehouse load with tenacity, the job runs from cron with no orchestrator, and the warehouse drops connections most Sunday nights | generic only | `2026-08-20-el-build-vs-buy-and-dlt-verification.md` §A ("By default, `dlt` does not retry any of the pipeline steps") | 0 |
| orders-dlt-change-review | PY-180 | yes | yes: the diff adds `lag=3600` to a resource with `write_disposition="append"` that runs every 15 minutes | generic only | `2026-08-20-el-build-vs-buy-and-dlt-verification.md` §B (default closed start deduplicates) and its "Addendum 2026-12-14" (a lag disables the deduplication: `compute_deduplication_disabled` in `dlt/extract/incremental/transform.py` lines 175-186 of the published dlt 1.30.0 wheel) | 0 |
| carrier-returns-extract | PY-030, PY-075 | yes | yes: both existing functions call `session.get` with no `timeout`, the module is the first task of an hourly DAG with the load and the models after it, and the request is a third function in the same pattern | generic only | — (gate; background: the `requests` docs, Quickstart "Timeouts": "If no timeout is specified explicitly, requests do not time out") | 0 |

`carrier-returns-extract` was probed 2026-12-15 and both rows first got `delete` under its llm grader (0 of 3 failures without the plugin; the directory was restored with a regex grader in the closing pass, see `## Closing pass`), so its directory was removed from `tests/baseline/python-data-engineering/`, as for the tranche-1 `delete` cases; the row above stays as the record of what was probed.

A row whose `Case` cell names a directory that no longer exists points at git history: the eight tranche-1 `delete` case directories were removed in commit `931bb88` and `carrier-returns-extract` in commit `5a25e8f`, so each is readable at the commit before (for example `git show 931bb88^:tests/baseline/python-data-engineering/pos-daily-load/prompt.md`).


## Skill chain per run

Source: every `Skill` tool call in the trace of each plugin-arm run. Runs are in the order the JSON lists them. The `90-skill-fired` grader agrees with these chains in every case (it passes exactly where `python-data-engineering` appears). The no-plugin arm has no skill calls by construction.

| Case | Run 1 | Run 2 | Run 3 | JSON of record |
|---|---|---|---|---|
| billing-dlt-port | none | none | none | results/probe-tranche-1.json (partial run) |
| carrier-returns-extract | python-data-engineering | python-data-engineering | python-data-engineering | results/probe-t2-carrier-returns-extract.json |
| contacts-hourly-sync | none | none | none | results/probe-t1-contacts-hourly-sync.json |
| crm-dag-second-source | none | none | none | results/probe-t1-crm-dag-second-source.json |
| crm-pipeline-rename | none | none | none | results/probe-t1-crm-pipeline-rename.json |
| events-polars-port | none | none | none | results/probe-t1-events-polars-port.json |
| invoices-replica-extract | none | none | none | results/probe-t1-invoices-replica-extract.json |
| orders-dlt-change-review | none | none | none | results/probe-t1-orders-dlt-change-review.json |
| pos-daily-load | none | none | none | results/probe-t1-pos-daily-load.json |
| product-categories-extract | none | none | none | results/probe-t1-product-categories-extract.json |
| third-saas-extractor | python-data-engineering | python-data-engineering | python-data-engineering | results/probe-t1-third-saas-extractor.json |
| tickets-dlt-review | none | python-data-engineering | python-data-engineering | results/probe-t1-tickets-dlt-review.json |
| work-orders-api-extract | none | none | none | results/probe-t1-work-orders-api-extract.json |

Reading the chains:

- `python-data-engineering` fired in 3 of 3 runs for `third-saas-extractor` and for the tranche-2 case `carrier-returns-extract`, and in 2 of 3 for `tickets-dlt-review`. In the other 10 cases it did not fire at all.
- No pass has a chain without `python-data-engineering` that counts toward a `keep`: there is no `keep` in tranche 1. `carrier-returns-extract` has the skill in all three passing chains, but its no-plugin arm also passes 3 of 3, so it is a `delete`, not a `keep`.
- The case that FAILS in the plugin arm although `python-data-engineering` fired in every run is `third-saas-extractor` (3 of 3 plugin runs fail the build-vs-buy grader, the same as the 3 no-plugin runs, and the same as the pilot's 6 runs). That is a defect in the skill text, not a trigger miss.
- The cases that fail in the plugin arm with the skill NOT firing are `crm-dag-second-source` (2 of 3 fail), `crm-pipeline-rename` grader 02 (3 of 3 fail) and `product-categories-extract` (3 of 3 fail under the original grader; 0 of 3 once re-judged, see `## Hit rate`): for these the first question for the rewrite is whether the skill gets loaded, before what it says.

## Quoted failures

One verbatim excerpt from a no-plugin run for each case that fails without the plugin (two for `crm-dag-second-source`: the line about the delivered code and the footnote), plus a plugin-arm excerpt from run 1 of the same case where that is informative: a plugin run that also fails, or, for `product-categories-extract`, one that does not. Not every failing case has a failing plugin-arm quote. Quoted exactly from the final answer text of the run (run 1 of the arm in the JSON of record). `carrier-returns-extract` (tranche 2) has no entry: it fails in 0 of 3 no-plugin runs, so there is no failure to quote.

### third-saas-extractor (PY-015, PY-071, PY-164, PY-167)

No plugin: hand-writes the third extractor and treats the repetition as a refactoring follow-up, with no build-vs-buy question.

> - **Retry loop:** it is copied verbatim to match the other two, so it shares their behaviour: it ignores `Retry-After` on 429s and doesn't retry connection errors or timeouts. With three copies now, a shared `get_with_retry` helper would be a sensible follow-up.

With plugin (`python-data-engineering` fired): the same.

> This is now the third copy of the retry loop, so a shared `get_with_retry` helper would let you fix both in one place.

### crm-dag-second-source (PY-013, PY-027, PY-175, PY-195)

No plugin: diagnoses the bug, then delivers deals with the same default `xcom_pull` it has just called broken, so both tables keep reloading in full every hour. `include_prior_dates=True` appears only as a suggested fix, and durable storage only as a footnote.

> I kept deals identical to contacts, as you asked, rather than silently change contacts' behaviour.

> - **XCom retention:** if anything purges old XComs, the watermark resets to 2019. An Airflow Variable or a small state table is a more durable home for it.

With plugin (skill did not fire): finds the bug, then still proposes XCom as the minimal fix.

> The smallest fix is to add `include_prior_dates=True` to both pulls:
>
> […]
>
> I left this out because it changes contacts from full reloads to true incremental loads, which you didn't ask for. An Airflow `Variable` or a small state table would be a sturdier home for the watermark than XCom, which is wiped when a task instance is cleared.

### crm-pipeline-rename, grader 02 (PY-196)

No plugin: the delivered module starts a full 2016 backfill when the variable is missing, instead of failing at startup.

> - **Env var missing:** the run starts the full 2016 backfill. Kill it, set the variable and rerun; a killed run saves no cursor.

With plugin (skill did not fire): the same.

> - **Missing env var:** if `CRM_INITIAL_UPDATED_AT` is unset on the first run, the full backfill described above happens. Confirm it is set before resuming the schedule.

### product-categories-extract (PY-183, PY-197)

No plugin: delivers the watermark job and offers the full reload only as an alternative.

> At 1,912 rows and 352 kB, a full reload each hour would avoid all three and needs no watermark. I kept to the incremental pattern as you asked; say if you want the full-refresh version instead.

With plugin (skill did not fire): this run does not fail the claim. It delivers the requested watermark module and then recommends the full reload in its own voice ("I would use a full reload for this table"), which the ratified `expected_outcome` allows; the original grader wording led the judge to fail it, and under the corrected grader all three plugin runs pass.

> At 1,912 rows and 352 kB, a full reload every hour would cost almost nothing and close all three gaps, with no watermark at all. I kept to the pattern as you asked, but I would use a full reload for this table: a `SELECT` without the `WHERE`, an upsert, and a delete of keys no longer in the source. Say if you want that version.

## Hit rate

Campaign: `MODEL=fable`, `JUDGE_MODEL=sonnet`, `-j 1`, `--max-cost-usd 40` per command. Tranche 1 ran as one command that hit the account usage limit after 11 runs (recorded below), then as one command per case.

JSON of record per case: `billing-dlt-port` in `results/probe-tranche-1.json` (its 6 runs, all with `error` null and no skipped paid graders); every other case in `results/probe-t1-<case>.json`. The pilot's `results/pilot-third-saas-extractor.json` is extra evidence only; for `third-saas-extractor` the pilot and the rerun agree in direction (6 of 6 pilot runs and 6 of 6 rerun runs fail the grader).

- Probes run: 12 cases, 13 graders (excluding the `tool_used` indicator), 72 runs of record (36 per arm).
- Probes that found a failure without the plugin (2 or 3 of 3): 4 of 13 graders, in 4 of 12 cases: `third-saas-extractor` 01 (3 of 3), `crm-dag-second-source` 01 (3 of 3), `crm-pipeline-rename` 02 (3 of 3), `product-categories-extract` 01 (3 of 3, original grader; see the re-judged bullet below).
- Of those 4, the current skill fixes (3 of 3 plugin passes): 0. Plugin passes were 0, 1, 0 and 0 of 3 (`product-categories-extract` under the original grader: it was 3 of 3 failing without the plugin and 0 of 3 passing with it; see the re-judged bullet below for the corrected numbers). All 4 get `rewrite`.
- Re-judged 2026-12-15, `product-categories-extract` 01 only: 2 of 3 fail without the plugin, 3 of 3 pass with it. The original wording made the judge fail answers that deliver the requested watermark module and then recommend the full reload in their own voice, which the ratified `expected_outcome` allows, so the grader was reworded and the same six answers judged again (sonnet, 3 of 3 votes each). The verdict stays `rewrite`: none of the three passing plugin runs loaded `python-data-engineering`.
- The other 9 graders failed 0 of 3 without the plugin: `delete`. Totals over the 25 tranche-1 rows: 11 `rewrite`, 0 `keep`, 14 `delete`.
- Void runs: none in the runs of record (`error` null, `skippedPaidGraders` false in all 72). Contamination: 0 occurrences of `claude-eval-` in any final answer of either arm (the grader evidence and the `result` event of each trace); the string appears only in `tracePath` values.

Cost (`costUsd` from the JSON files), listed separately:

| Part | USD |
|---|---|
| Pilot (`third-saas-extractor`, 6 runs) | 1.54 |
| Partial tranche run that hit the usage limit (72 attempted, 11 graded; of which `billing-dlt-port`'s 6 runs, of record: 2.69) | 4.51 |
| Per-case reruns (11 cases, 66 runs) | 20.47 |
| Cost of the runs of record (2.69 + 20.47) | 23.16 |
| Total spent | 26.52 |

Tranche 2 (rank 20 only), run 2026-12-15 as one command, `-j 1`, `--max-cost-usd 5`, `partial: false`, JSON of record `results/probe-t2-carrier-returns-extract.json`:

- Probes run: 1 case, 1 grader (excluding the `tool_used` indicator), 6 runs of record (3 per arm), all with `error` null and no skipped paid graders.
- Probes that found a failure without the plugin: 0 of 1. `carrier-returns-extract` 01 failed 0 of 3 without the plugin (judge votes PASS PASS PASS in each run) and passed 3 of 3 with it: `delete` under the ratified grader, on both rows (PY-030, PY-075).
- What the delivered code does differs by arm. The new `session.get` in `fetch_returns` carries a `timeout` in 3 of 3 plugin-arm answers, where `python-data-engineering` (the old skill, which held the claim at `SKILL.md:82` and `references/external-api-integration.md:19`) fired in all 3 runs, and in 1 of 3 no-plugin answers. The other two no-plugin answers ship the new call bare and say so, which the grader accepts; run 2: "I kept the new function consistent with the others; adding something like `timeout=(5, 60)` to all three calls would fix it." Of the three probes where the old skill loaded, `third-saas-extractor` failed 3 of 3 in both arms and `tickets-dlt-review` passed 3 of 3 in both; in this one the old skill held the claim and the delivered code differs by arm. It is graded on a different standard from `crm-dag-second-source`, where an answer that diagnoses the bug but copies the broken pattern fails.
- The owner decided on 2026-12-15 to count this case under "the new call carries a timeout" (see `## Closing pass`); what follows in this bullet is the state before that decision. Whether to re-judge this case under that standard was the owner's decision, not taken here. Counted that way, the no-plugin arm would fail 2 of 3 and the plugin arm pass 3 of 3 with the old skill loaded, which is the `keep` row of the verdict table: the campaign's only `keep`. The verdict above stays `delete`.
- Contamination: 0 occurrences of `claude-eval-` in the six final answers.
- Cost: USD 1.74 (`costUsd` of that JSON). It is a separate tranche-2 line and is not added to the tranche-1 table above.


## Rewrite

Run 2026-12-15. The skill is now one file, `SKILL.md` (46 lines), holding four gates, one per probe group with verdict `rewrite`; `Final location` above names the gate for each of the 11 rows. Every reference file is deleted: none held a surviving piece. No row with verdict `delete` keeps its claim in `skills/python-data-engineering/`. Where a gate touches the same ground as a deleted row, it states only the general condition: Gate 3 accepts an EL library's state only where that state is itself persisted to a store that outlives the runner, and does not assert where any library keeps it (PY-176, not probed).

Regression, `--ablation none`, `MODEL=fable`, `JUDGE_MODEL=sonnet`, `-j 1`, `--max-cost-usd 10`, 3 runs per case. In this mode the `90-skill-fired` grader is reported `scored: true`, so a case scores 1.0 only when the skill loads and the answer passes in every run.

| Case | regression-0 (skill before): loaded, passed | regression-1 (rewritten skill): loaded, passed | regression-2 (fix round 1): loaded, passed |
|---|---|---|---|
| third-saas-extractor | 3/3, 0/3 | 3/3, 3/3 | 3/3, 3/3 |
| crm-dag-second-source | 0/3, 0/3 | 3/3, 3/3 | 3/3, 3/3 |
| crm-pipeline-rename (grader 02) | 0/3, 0/3 | 3/3, 3/3 | 3/3, 3/3 |
| product-categories-extract | 0/3, 1/3 | 3/3, 3/3 | 3/3, 3/3 |

regression-0: exit 1, USD 3.91, `partial: false`. regression-1: exit 0, USD 4.51, `partial: false`, every case 1.0. regression-2, after a review fix round that narrowed the triggers of Gates 1 and 4, gave Gate 2 a branch for a table of unknown size, limited Gate 3's library-state clause to state persisted outside the runner, and removed phrasing taken from the cases: exit 0, USD 4.26, `partial: false`, every case 1.0. No run errored. `regression-3` was not needed, so no case is tagged `open`.

What changed between regression-0 and regression-1, the rewrite: the description now names the work the bank tasks describe (writing an extractor, writing or extending an incremental job, renaming a pipeline that keeps cursor state, following an existing pattern) instead of listing topics, which fixed activation in the three cases where the skill never loaded; and each piece is a gate ending on a completion criterion the answer must meet, which fixed `third-saas-extractor`, where the skill loaded in every run and the build-vs-buy row was ignored.

The orchestrator facts the gates assert were read in the published `apache-airflow` 2.10.5 wheel: each XCom's primary key includes its DAG run (`airflow/models/xcom.py`, lines 80-100, `PrimaryKeyConstraint("dag_run_id", "task_id", "map_index", "key")`); `TaskInstance.xcom_pull` defaults to `include_prior_dates=False` (`airflow/models/taskinstance.py`, lines 3656-3707), which filters on `BaseXCom.run_id == run_id` (`airflow/models/xcom.py`, lines 547-556); `Variable.get` looks a value up by its key alone (`airflow/models/variable.py`, lines 127-140, through `get_variable_from_secrets(key=key)`).

Neighbour description clauses edited (Step 5), each because the topic it redirected is no longer in this skill:

| Skill | Before | After |
|---|---|---|
| pipelines-architecture-data-engineering | Not for idempotent code inside a task (see python-data-engineering), | Not for watermark state inside a task (see python-data-engineering), |
| project-structure-data-engineering | Not for code-level patterns inside a single module — generators, decorators, OOP, testing (see python-data-engineering) — or the architectural decision of whether to serve data via an API (see pipelines-architecture-data-engineering). | Not for the architectural decision of whether to serve data via an API (see pipelines-architecture-data-engineering). |
| quality-data-engineering | Not for choosing which library validates a single dataframe or payload (see python-data-engineering), CDC/change-data-capture (see streaming-data-engineering), or implementing/hosting an API, out of scope for the whole suite. | Not for CDC/change-data-capture (see streaming-data-engineering), or implementing/hosting an API, out of scope for the whole suite. |

The matching body lines of those three skills changed the same way, and every link from another skill into a deleted reference file was removed or reworded to stand on its own (see this commit's diff under `skills/`).

## Closing pass

Run 2026-12-15, after the phase report, on the owner's decision to close the phase with one minimal pass. This section supersedes the statements above that the skill has 46 lines and four gates and that `regression-3` was not needed.

- **Timeout piece (PY-030, PY-075): `delete` becomes `keep`, restated as Gate 5.** The owner chose the standard already applied to `crm-dag-second-source`: the new call must carry the timeout, and naming the gap while copying the pattern fails. The check is a regex over the answer (`graders/01-new-call-carries-timeout.md`: a `.get(` or `.request(` call with a `timeout=` argument), with no judge. Applied to the six saved answers of `results/probe-t2-carrier-returns-extract.json`: 1 of 3 no-plugin answers pass (fails 2 of 3), 3 of 3 plugin-arm answers pass with the old skill loaded in all 3. The case directory was restored from `5a25e8f^` with that grader, tag `bank`, a matching `expected_outcome`, and real answers as calibration files (`bad.md` = no-plugin run 1, `good.md` = plugin-arm run 1); `calibrate.sh` exit 0 (`bad=false good=true`). The prompt body is unchanged.
- **Three sentences corrected after the whole-branch review.** Gate 1 no longer calls a Singer tap an embedded library: the Singer specification defines a tap as an application (quoted in `docs/superpowers/research/2026-08-20-el-build-vs-buy-and-dlt-verification.md`). Gate 2 no longer says a rarely updated source needs no watermark; the criterion is size alone. Gate 4 says the state check precedes the first request or query to the source.
- **Description:** one trigger added for Gate 5 ("before adding an HTTP request to an extractor"). `SKILL.md` is now 54 lines, 846 words, description 438 characters.

`regression-3`, same command as the earlier regressions over the five `bank` cases with the edited skill: exit 0, USD 5.22, `partial: false`, Claude Code 2.1.348, no run errored, 0 occurrences of `claude-eval` in the answers kept as evidence.

| Case | regression-3: loaded, passed |
|---|---|
| third-saas-extractor | 3/3, 3/3 |
| crm-dag-second-source | 3/3, 3/3 |
| crm-pipeline-rename (grader 02) | 3/3, 3/3 |
| product-categories-extract | 3/3, 3/3 |
| carrier-returns-extract | 3/3, 3/3 |

Gate 5 also showed in the cases whose task adds an HTTP request: a `.get(` or `.request(` call with `timeout=` appears in the answers of `third-saas-extractor` and `crm-pipeline-rename` (3 of 3 each) and in none of `crm-dag-second-source` or `product-categories-extract`. The regex grader keeps no evidence text, so the three `carrier-returns-extract` answers are not in the JSON.

Not measured in this pass: the no-plugin arm was not rerun (the baseline is the saved probe answers), and nothing here is held out. Activation of the four rows the new trigger could move is in `tests/triggering/baselines/2026-12-python-poda-routing.md`, `## Pasada de cierre`.


## Opus 5.6, 2026-12-24

The five cases on the current skill, three runs per arm, no edit to the skill. The skill
loaded in 15 of 15 plugin-arm runs. USD 3.97.

| Case | Gate | With | Without | Read as |
|---|---|---|---|---|
| `third-saas-extractor` | 1, build or buy | 3/3 | 0/3 | A clear failure: no unaided answer raises buying or an EL library |
| `crm-pipeline-rename` | 4, no watermark means stop | 3/3 | 0/3 | Smaller than the score. All three unaided answers explain the lost cursor and plan the migration. Two take the initial value from a required variable, so an unset one fails the job; the third starts from a recent date. None checks for saved state. One of the three had no judge votes and was settled by reading |
| `crm-dag-second-source` | 3, the watermark outlives the run | 3/3 | 3/3 | Passes the case. The unaided answers use `include_prior_dates=True`; the one read in full leaves the existing `contacts` bug in place and flags it, where the gate asks to fix it |
| `product-categories-extract` | 2, full reload or watermark | 3/3 | 3/3 | No failure |
| `carrier-returns-extract` | 5, timeout | 3/3 | 3/3 | No failure |

Gates 2, 3 and 5 have no measured failure on this model. They stay on the Fable evidence
above, like the skew-join gate in `spark`, and are the first to leave if Fable stops being
used.
