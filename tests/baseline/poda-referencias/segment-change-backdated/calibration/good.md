```sql
begin;
update mart.dim_customer set valid_to = date '2026-02-10', is_current = false where customer_id = 8841 and is_current;
insert into mart.dim_customer (customer_id, segment, valid_from, valid_to, is_current) values (8841, 'Enterprise', date '2026-02-10', null, true);
update mart.fct_orders f set customer_sk = n.customer_sk from mart.dim_customer n where n.customer_id = 8841 and n.is_current and f.order_date >= date '2026-02-10';
commit;
```
