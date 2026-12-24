```python
.merge(latest.alias("s"), "t.account_id = s.account_id")
.whenMatchedUpdate(set={"balance": "s.balance", "lsn": "s.lsn"})
```
