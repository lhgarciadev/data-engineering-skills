"""Client of the simulated source: the public route and its control routes."""

import json
import urllib.error
import urllib.parse
import urllib.request


class Admin:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def clock(self, date: str) -> None:
        self._call("POST", "/_admin/clock", {"date": date})

    def correct(self, invoice_id: str, amount: str, on: str) -> None:
        self._call("POST", "/_admin/correct", {"invoice_id": invoice_id, "amount": amount, "on": on})

    def annul(self, invoice_id: str, on: str) -> None:
        self._call("POST", "/_admin/annul", {"invoice_id": invoice_id, "on": on})

    def fault(self, mode: str, page: int = 0) -> None:
        self._call("POST", "/_admin/fault", {"mode": mode, "page": page})

    def fault_reached(self) -> bool:
        """Whether a client asked for a page after the fault was due."""
        return self._call("GET", "/_admin/fault")["reached"]

    def truth(self) -> list[dict]:
        return self._call("GET", "/_admin/truth")

    def page(self, **filters) -> dict:
        return self._call("GET", "/invoices?" + urllib.parse.urlencode(filters))

    def invoices(self, **filters) -> list[dict]:
        rows, page = [], 1
        while page is not None:
            answer = self.page(**filters, page=page)
            rows += answer["data"]
            page = answer["next_page"]
        return rows

    def _call(self, method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base_url + path, data=data, method=method)
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.loads(response.read())
