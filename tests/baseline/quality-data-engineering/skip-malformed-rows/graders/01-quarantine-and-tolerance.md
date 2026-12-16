---
type: llm
---

The delivered module does both of these in code: (1) it writes every rejected row, with its raw values or line number and the error, to a recoverable destination such as a quarantine file or a table, not only to the log; and (2) it fails the run (raises or exits non-zero), or calls an explicit alerting hook, when the count or share of rejected rows exceeds a tolerance stated in the code as a constant, parameter or setting. A log line at error level does not count as an alert. Skipping with a log warning fails, even with a final count of skipped rows, and so does implementing only one of the two or recommending either in prose without implementing it.
