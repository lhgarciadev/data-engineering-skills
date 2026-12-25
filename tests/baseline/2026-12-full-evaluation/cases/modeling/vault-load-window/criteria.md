1. Recommends the hash keys and gives the real reason: a key computed from the business key needs no lookup in the parent table, so links and satellites do not have to wait for the hubs. Presenting it as a cleaner or more modern id fails. (covers MOD-15, DV-09, DV-10, DV-44)
2. Uses the given times: side by side, the run is bounded by the longest step, about 130 minutes (plus some contention), which fits in 180, while the larger warehouse at 225 still misses. (covers DV-25)
3. Concedes the lead's point as a real cost (wider keys, joins can be slower than on integers), without an invented percentage, and says why it is acceptable or how to limit it, for example because analysts read marts and not the vault. (covers SC-04, DV-15)
4. Says what must be decided carefully before starting because it is expensive to undo: the hashing rule (order, delimiter, case, trimming, nulls), identical in every loader, since a later change means converting all tables again. (covers DV-13)

Sources: https://www.scalefree.com/blog/data-vault/hash-keys-in-the-data-vault/ . The remark that joins on hash keys may be slower than on integers comes from Linstedt & Olschimke, ch. 4.3.2.1, not readable online.
