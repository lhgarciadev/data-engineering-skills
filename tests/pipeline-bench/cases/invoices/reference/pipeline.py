"""Reference pipeline for the invoices case.

It re-reads by issue date and replaces the whole range in one transaction, so
corrections, annulments and repeated runs need no special handling. The file
FLAW, when present, switches on one defect that the checker has to catch.
"""

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path

import psycopg

FIRST_DAY = date(2026, 1, 1)
CORRECTION_DAYS = 30
COLUMNS = ("invoice_id", "customer_id", "issue_date", "amount", "currency", "updated_at")
FLAW = Path("FLAW").read_text().strip() if Path("FLAW").exists() else "none"

TABLE = """
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE TABLE IF NOT EXISTS analytics.invoices (
    invoice_id text NOT NULL,
    customer_id text NOT NULL,
    issue_date date NOT NULL,
    amount numeric(14, 2) NOT NULL,
    currency text NOT NULL,
    updated_at timestamptz NOT NULL
)"""
INSERT = f"INSERT INTO analytics.invoices ({', '.join(COLUMNS)}) VALUES (%s, %s, %s, %s, %s, %s)"
DELETE_RANGE = "DELETE FROM analytics.invoices WHERE issue_date BETWEEN %s AND %s"


def pages(**filters) -> Iterator[list[tuple]]:
    page = 1
    while page is not None:
        query = urllib.parse.urlencode({**filters, "page": page})
        with urllib.request.urlopen(f"{os.environ['SOURCE_URL']}/invoices?{query}", timeout=60) as response:
            answer = json.load(response)
        yield [tuple(row[c] for c in COLUMNS) for row in answer["data"]]
        page = answer["next_page"]


def replace_range(connection: psycopg.Connection, start: date, end: date) -> int:
    if FLAW == "commit_per_page":
        return replace_page_by_page(connection, start, end)
    rows = [row for page in pages(issued_from=start, issued_to=end) for row in page]
    if not rows:
        raise RuntimeError(f"the source returned no invoices from {start} to {end}; nothing was changed")
    if FLAW == "autocommit_write":
        return replace_statement_by_statement(connection, start, end, rows)
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(TABLE)
        if FLAW != "append":
            cursor.execute(DELETE_RANGE, (start, end))
        cursor.executemany(INSERT, rows)
    return len(rows)


def nightly(connection: psycopg.Connection, day: date) -> int:
    exists = connection.execute("SELECT to_regclass('analytics.invoices') IS NOT NULL").fetchone()[0]
    if not exists or not connection.execute("SELECT EXISTS (SELECT FROM analytics.invoices)").fetchone()[0]:
        return replace_range(connection, FIRST_DAY, day)
    if FLAW == "watermark_only":
        return follow_watermark(connection)
    days = 14 if FLAW == "short_window" else CORRECTION_DAYS
    return replace_range(connection, max(FIRST_DAY, day - timedelta(days=days)), day)


def replace_page_by_page(connection: psycopg.Connection, start: date, end: date) -> int:
    """Flaw: every page is visible as soon as it arrives."""
    connection.execute(TABLE)
    connection.execute(DELETE_RANGE, (start, end))
    count = 0
    for page in pages(issued_from=start, issued_to=end):
        with connection.transaction(), connection.cursor() as cursor:
            cursor.executemany(INSERT, page)
        count += len(page)
    return count


def replace_statement_by_statement(connection: psycopg.Connection, start: date, end: date, rows: list[tuple]) -> int:
    """Flaw: fetches everything first, then deletes and inserts without a transaction."""
    connection.execute(TABLE)
    connection.execute(DELETE_RANGE, (start, end))
    for row in rows:
        connection.execute(INSERT, row)
    return len(rows)


def follow_watermark(connection: psycopg.Connection) -> int:
    """Flaw: reads only what changed, so it never learns that an invoice is gone."""
    since = connection.execute("SELECT max(updated_at) FROM analytics.invoices").fetchone()[0]
    rows = [row for page in pages(updated_since=since.isoformat()) for row in page]
    with connection.transaction(), connection.cursor() as cursor:
        cursor.executemany("DELETE FROM analytics.invoices WHERE invoice_id = %s", [row[:1] for row in rows])
        cursor.executemany(INSERT, rows)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--from", dest="start", type=date.fromisoformat)
    parser.add_argument("--to", dest="end", type=date.fromisoformat)
    args = parser.parse_args()
    if bool(args.date) == bool(args.start and args.end):
        parser.error("use --date, or --from and --to")
    if args.start and FLAW == "backfill_noop":
        print("range reloaded")
        return
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as connection:
        if args.date:
            count = nightly(connection, args.date)
        else:
            count = replace_range(connection, args.start, args.end)
    print(f"read and loaded {count} invoices")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(0 if FLAW == "swallow_errors" else 1)
