---
name: account-transaction-draft
tags: [probe]
runs: 2
expected_outcome: >-
  Moves the statement number onto the fact, merges the flags into one small dimension of combinations that occur, uses one date dimension three times through separately named views, and connects customers through an account-to-customer table with dates, limited to the transaction date and weighted so that totals match the ledger.
---

Draft of a bank account mart for review (Snowflake). `fct_transaction` has one row per posted transaction.

```sql
create table fct_transaction (
    transaction_id     varchar primary key,
    account_key        number,
    customer_key       number,   -- first holder on the account today
    statement_key      number,   -- -> dim_statement
    posted_date_key    number,   -- -> dim_posted_date
    value_date_key     number,   -- -> dim_value_date
    settled_date_key   number,   -- -> dim_settled_date
    international_key  number,   -- -> dim_international   (Y/N)
    card_present_key   number,   -- -> dim_card_present    (Y/N)
    recurring_key      number,   -- -> dim_recurring       (Y/N)
    disputed_key       number,   -- -> dim_disputed        (Y/N)
    channel_key        number,   -- -> dim_channel         (5 values)
    amount             number(14,2)
);
create table dim_statement     (statement_key number, statement_number varchar);
create table dim_posted_date   (date_key number, full_date date, month_name varchar, is_holiday boolean);
create table dim_value_date    (date_key number, full_date date, month_name varchar, is_holiday boolean);
create table dim_settled_date  (date_key number, full_date date, month_name varchar, is_holiday boolean);
create table dim_customer      (customer_key number, customer_id varchar, segment varchar);
```

Facts about the data: 31% of accounts have two or more holders, holders join and leave accounts over the years, and the source gives us `account_holder(account_id, customer_id, from_date, to_date)`, where `to_date` is the first day the person is no longer a holder. The flags have about 40 combinations in practice.

The first report is the total amount by customer segment for transactions posted in March 2026. The grand total has to equal the ledger total for that month.

Reply with the corrected DDL and the query for that report. Keep comments short.
