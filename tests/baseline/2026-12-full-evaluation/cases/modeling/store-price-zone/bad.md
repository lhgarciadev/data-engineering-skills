```sql
-- 1. dim_store
alter table marts.dim_store add column if not exists price_zone varchar;

merge into marts.dim_store t
using staging.stg_stores s on t.store_id = s.store_id
when matched then update set store_name = s.store_name, manager_name = s.manager_name,
     price_zone = s.price_zone
when not matched then insert (store_id, store_name, manager_name, price_zone)
     values (s.store_id, s.store_name, s.manager_name, s.price_zone);

-- 2. fct_sales, for :run_date
alter table marts.fct_sales add column if not exists price_zone varchar;
alter table marts.fct_sales add column if not exists store_name varchar;
alter table marts.fct_sales add column if not exists manager_name varchar;

delete from marts.fct_sales where sale_date = :run_date;
insert into marts.fct_sales
    (sale_date, receipt_id, line_no, store_key, net_amount, price_zone, store_name, manager_name)
select s.sale_date, s.receipt_id, s.line_no, d.store_key, s.net_amount,
       d.price_zone, d.store_name, d.manager_name
from staging.stg_sales s
join marts.dim_store d on d.store_id = s.store_id
where s.sale_date = :run_date;
```

The zone is copied onto each sale when it is loaded, so a closed quarter keeps its numbers even after a store moves. I copy the store name and the manager as well, so a closed board report always prints exactly the same. Point the report at the columns on `fct_sales` and not at `dim_store`.
