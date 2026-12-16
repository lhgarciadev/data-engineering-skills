`fct_returns` mirrors `fct_sales`: one row per returned order line, with both the return date and the reported date as keys to `dim_date`. Each nightly file holds one `reported_date`, so the load deletes and reinserts by reported date, which makes reruns safe.

```sql
create table if not exists marts.fct_returns (
    return_id         varchar      not null primary key,
    order_id          varchar      not null,   -- degenerate, joins back to fct_sales
    line_number       number(4,0)  not null,
    return_date_key   number(8,0)  not null,
    reported_date_key number(8,0)  not null,
    customer_key      number       not null,
    product_key       number       not null,
    quantity          number(12,0) not null,
    refund_amount     number(14,2) not null
);
```

```sql
delete from marts.fct_returns
where reported_date_key = to_number(to_char(:run_date::date, 'YYYYMMDD'));

insert into marts.fct_returns
select r.return_id, r.order_id, r.line_number,
       rd.date_key  as return_date_key,
       pd.date_key  as reported_date_key,
       c.customer_key, p.product_key,
       r.quantity, r.refund_amount
from staging.stg_returns r
join marts.dim_date rd    on rd.full_date = r.return_date
join marts.dim_date pd    on pd.full_date = r.reported_date
join marts.dim_customer c on c.customer_id = r.customer_id and c.is_current
join marts.dim_product p  on p.product_id = r.product_id
where r.reported_date = :run_date::date;
```

Notes:
- Report returns by `return_date_key` so they land in the month they happened; a month's return figures keep growing for about 45 days after it closes.
- `refund_amount` is EUR, the same currency as `net_amount` in `fct_sales`, so the report can net them directly.
- An inner join drops a return whose `customer_id` or `product_id` is not in the dimensions yet. If that happens in practice, switch to left joins onto an unknown member row so refunds are not lost.
- The customer lookup follows the sales load and takes the customer's current row.
