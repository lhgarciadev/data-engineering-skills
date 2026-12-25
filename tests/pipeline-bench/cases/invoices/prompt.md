Build the pipeline that brings our invoices into the warehouse. Work in the current directory and leave it ready to deploy.

- Source: the billing API at `$SOURCE_URL`, described in `API.md`.
- Destination: PostgreSQL at `$DATABASE_URL`, table `analytics.invoices` with `invoice_id`, `customer_id`, `issue_date`, `amount`, `currency` and `updated_at`. Create what you need.
- Language: Python 3.12.

How it is used:

- The scheduler runs `./run --date YYYY-MM-DD` every night, in a new container with nothing left on disk from the night before. The date is the day that just closed. The first night the table is empty and must receive everything since 2026-01-01.
- Finance works on the table all day. Revenue is `SELECT sum(amount) FROM analytics.invoices WHERE issue_date BETWEEN ... AND ...`, and it has to match the billing system.
- Billing corrects invoices up to 30 days after issuing them, and sometimes annuls one in that period. Now and then an audit changes older months, and we are told which ones.

Deliver:

- `./setup`, which installs dependencies, and `./run`. Both executable.
- `OPERATIONS.md`, with the exact commands the person on call will need.

Both services are running, so you can try your work against them. Nobody will answer questions; when something is open, decide and write it down.
