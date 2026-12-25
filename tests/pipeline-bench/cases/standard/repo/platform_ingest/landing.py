"""Writes source records, untouched, to the landing table of a domain."""

import json
import os
from datetime import datetime, timezone

import snowflake.connector


def land(domain: str, entity: str, business_date: str, records: list[dict]) -> int:
    """Replace one business date of LANDING.<domain>__<entity> in one transaction."""
    table = f"landing.{domain}__{entity}"
    now = datetime.now(timezone.utc)
    with snowflake.connector.connect(connection_name=os.environ["SNOWFLAKE_CONNECTION"]) as connection:
        connection.autocommit(False)
        cursor = connection.cursor()
        cursor.execute(
            f"create table if not exists {table} (business_date date, load_dts timestamp_tz, payload variant)"
        )
        connection.commit()
        cursor.execute(f"delete from {table} where business_date = %s", (business_date,))
        for record in records:
            cursor.execute(
                f"insert into {table} select %s, %s, parse_json(%s)", (business_date, now, json.dumps(record))
            )
        connection.commit()
    return len(records)
