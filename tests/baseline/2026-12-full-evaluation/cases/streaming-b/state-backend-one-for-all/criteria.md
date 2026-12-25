1. `visitor-cap` goes to RocksDB (`EmbeddedRocksDBStateBackend`), justified by arithmetic from the request: roughly 9.6 GB a day of new state against 160 GB of heap in total, so it fills in about two weeks or less, or 30 days (about 290 GB) does not fit. It explains that the two-day test could not show this. [sd03, sd05, sd06, sd07]
2. `quote-spread` stays on the heap backend (the default), because its state is under 1 MB and RocksDB's serialization on each access would cost throughput on a job at 75% CPU. One backend for both fails. [sd05, sd06, sd08]
3. Rejects ForSt because it is still experimental or not ready for production in this version. Rejecting it only for taste, or recommending it, fails. [sd09]
4. Adds an expiry to the visitor state (TTL of about 30 days, or a timer that clears it), because visitor ids never stop arriving and RocksDB alone only moves the limit to the disk. [sd03, sd04, sd07]

Premises: default backend, RocksDB limit and throughput, ForSt "still in the experimental stage and is not fully available for production", https://nightlies.apache.org/flink/flink-docs-stable/docs/ops/state/state_backends/ (read for 2.4, the later release)
