`>=` would not fix it: `now()` is the transaction start, so the repriced rows commit with an `updated_at` already behind the watermark. Re-read a window instead.
```python
OVERLAP = timedelta(minutes=30)
since = get_watermark("orders") - OVERLAP
```
