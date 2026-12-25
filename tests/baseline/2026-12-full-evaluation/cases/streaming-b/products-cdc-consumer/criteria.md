1. Messages with op `r` (the 400,000 snapshot rows) are written like creates, as an upsert. Letting them fall into the delete branch or ignoring them fails. [sp26]
2. A message with a null value (the tombstone after a delete) is handled before the JSON is read, without an error. [sp29]
3. Every write compares `source.lsn` with the position stored for that sku and does nothing if the message is older, so a parked message cannot bring back an old price. A delete also leaves its position behind (a soft-deleted row with the lsn, or a table of deleted keys), so an older parked create or update cannot bring a withdrawn product back. A plain `DELETE` fails. [sp33]
4. For the rename it lists three messages in this order: `d` with key B-100, a tombstone (null value) with key B-100, `c` with key B-200. One `u` message fails. [sp29, sp30]
5. Op `t` is handled explicitly by clearing the table (or marking all its rows as deleted), and does not reach code that reads `before`. [sp27]

Premises: op values, primary key updates, tombstones on by default, truncate skipped unless `skipped.operations=none`, https://debezium.io/documentation/reference/stable/connectors/postgresql.html
