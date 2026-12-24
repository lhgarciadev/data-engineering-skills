```python
.merge(latest.alias("s"), "t.account_id = s.account_id")
.whenMatchedUpdate(condition="s.lsn > t.lsn", set={"balance": "s.balance", "lsn": "s.lsn"})
```
