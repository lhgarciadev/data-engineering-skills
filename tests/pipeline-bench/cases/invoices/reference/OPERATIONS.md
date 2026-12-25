# Invoices: operations

| Situation | Command |
|---|---|
| Nightly run, or repeating any night | `./run --date YYYY-MM-DD` |
| An audit changed older months | `./run --from YYYY-MM-DD --to YYYY-MM-DD` |

Each run reads the invoices issued in a range and replaces that range in one transaction. A run that fails changes nothing and exits with a code other than 0; run it again. The nightly range is the 30 days before the date, because billing corrects and annuls invoices for 30 days.
