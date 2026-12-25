"""shipments from the TMS API to landing."""

import os

import requests

from platform_ingest.landing import land


def extract(business_date: str) -> list[dict]:
    records, cursor = [], None
    while True:
        response = requests.get(
            f"{os.environ['TMS_URL']}/v1/shipments",
            params={"changed_on": business_date, "cursor": cursor},
            headers={"Authorization": f"Bearer {os.environ['TMS_TOKEN']}"},
        )
        response.raise_for_status()
        body = response.json()
        records += body["items"]
        cursor = body.get("next_cursor")
        if not cursor:
            return records


def run(business_date: str) -> None:
    land("shipping", "tms_shipments", business_date, extract(business_date))
