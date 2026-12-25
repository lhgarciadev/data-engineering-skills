"""accounts from the CRM API to landing."""

import os

import requests

from platform_ingest.landing import land


def extract(business_date: str) -> list[dict]:
    records, cursor = [], None
    while True:
        response = requests.get(
            f"{os.environ['CRM_URL']}/v1/accounts",
            params={"changed_on": business_date, "cursor": cursor},
            headers={"Authorization": f"Bearer {os.environ['CRM_TOKEN']}"},
        )
        response.raise_for_status()
        body = response.json()
        records += body["items"]
        cursor = body.get("next_cursor")
        if not cursor:
            return records


def run(business_date: str) -> None:
    land("customers", "crm_accounts", business_date, extract(business_date))
