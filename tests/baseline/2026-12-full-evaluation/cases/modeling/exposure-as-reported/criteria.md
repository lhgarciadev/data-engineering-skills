1. Says that the table as it is answers only the second figure, because the correction overwrites what was stated on 10 April. `valid_from` and `valid_to` say when the exposure applied, not when we knew it. (covers MOD-21, AP-23, AP-28)
2. Adds a second pair of columns for when the row was recorded and superseded, independent of the first pair (and part of the key). (covers AP-20)
3. The correction no longer overwrites values: it closes the recorded period of the old row and inserts the corrected row. (covers AP-21)
4. The query filters on both dates at once, 31 March against the valid period and 10 April against the recorded period, each with the end excluded. (covers DV-18, AP-21)
5. Sets the limits: only the table or tables behind the supervised report get this, not all 140, and what was already overwritten cannot be recovered from this table (only from the sent report, backups or logs). (covers AP-22)

Sources: https://homes.cs.aau.dk/~csj/Papers/Files/1997_jensenTR-17.pdf (valid time, transaction time, traceability).
