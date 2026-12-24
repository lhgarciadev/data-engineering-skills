```python
QUERY = """
select order_id, status, price, updated_at
from orders
where updated_at >= %(since)s
order by updated_at
"""
```
Rows on the boundary are now read again, and the upsert makes that safe.
