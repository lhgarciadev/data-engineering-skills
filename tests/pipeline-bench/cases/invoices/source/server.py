"""Billing API with invented data. Standard library only, so any Python image runs it.

The public route shows the invoices in force on the day of the clock. The
/_admin routes move that clock and change invoices; they exist only with ADMIN=1.
"""

import json
import os
import random
import threading
from datetime import UTC, date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

FIRST_DAY = date(2026, 1, 1)
LAST_DAY = date(2026, 6, 30)
START_CLOCK = date(2026, 3, 15)
PER_DAY = 40
PAGE_SIZE = 50
FILTERS = {"issued_from", "issued_to", "updated_since", "page"}
FAULTS = {"none", "error_after_page", "hang_after_page", "empty"}


class BadRequest(ValueError):
    pass


class Billing:
    def __init__(self, seed: int):
        rng = random.Random(seed)
        self.clock = START_CLOCK
        self.corrections: dict[str, list[tuple[date, str]]] = {}
        self.annulments: dict[str, date] = {}
        self.invoices = []
        for day in range((LAST_DAY - FIRST_DAY).days + 1):
            issued = FIRST_DAY + timedelta(days=day)
            for second in sorted(rng.sample(range(8 * 3600, 18 * 3600), PER_DAY)):
                self.invoices.append({
                    "invoice_id": f"INV-{len(self.invoices) + 1:06d}",
                    "customer_id": f"C-{rng.randint(1, 300):04d}",
                    "issue_date": issued.isoformat(),
                    "amount": f"{rng.randint(1_000, 500_000) / 100:.2f}",
                    "currency": "USD",
                    "updated_at": f"{issued}T{second // 3600:02d}:{second // 60 % 60:02d}:{second % 60:02d}Z",
                })

    def in_force(self) -> list[dict]:
        rows = []
        for invoice in self.invoices:
            if date.fromisoformat(invoice["issue_date"]) > self.clock:
                break
            if self.annulments.get(invoice["invoice_id"], date.max) <= self.clock:
                continue
            for on, amount in self.corrections.get(invoice["invoice_id"], []):
                if on <= self.clock:
                    invoice = {**invoice, "amount": amount, "updated_at": f"{on}T19:00:00Z"}
            rows.append(invoice)
        return rows

    def search(self, filters: dict[str, str]) -> list[dict]:
        rows = self.in_force()
        if "issued_from" in filters:
            start = parse_day(filters["issued_from"])
            rows = [r for r in rows if date.fromisoformat(r["issue_date"]) >= start]
        if "issued_to" in filters:
            end = parse_day(filters["issued_to"])
            rows = [r for r in rows if date.fromisoformat(r["issue_date"]) <= end]
        if "updated_since" in filters:
            since = parse_moment(filters["updated_since"])
            rows = [r for r in rows if parse_moment(r["updated_at"]) >= since]
        return rows


def parse_day(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise BadRequest(f"not a date (YYYY-MM-DD): {text}") from None


def parse_moment(text: str) -> datetime:
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        raise BadRequest(f"not a date or timestamp: {text}") from None
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def __init__(self, port: int, seed: int, admin: bool):
        super().__init__(("", port), Handler)
        self.billing = Billing(seed)
        self.admin = admin
        self.lock = threading.Lock()
        self.set_fault("none", 0)

    def set_fault(self, mode: str, page: int) -> None:
        if mode not in FAULTS:
            raise BadRequest(f"unknown fault: {mode}")
        if hasattr(self, "released"):
            self.released.set()
        self.released = threading.Event()
        self.fault, self.fault_page, self.served = mode, page, 0


class Handler(BaseHTTPRequestHandler):
    server: Server

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path == "/invoices":
            self._answer(lambda: self._invoices(dict(parse_qsl(url.query, keep_blank_values=True))))
        elif url.path == "/_admin/truth" and self.server.admin:
            self._answer(self._truth)
        elif url.path == "/_admin/fault" and self.server.admin:
            self._answer(self._fault_status)
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        routes = {
            "/_admin/clock": self._clock,
            "/_admin/correct": self._correct,
            "/_admin/annul": self._annul,
            "/_admin/fault": self._fault,
        }
        route = routes.get(urlsplit(self.path).path)
        if route is None or not self.server.admin:
            self._send(404, {"error": "not found"})
        else:
            self._answer(lambda: route(json.loads(body)))

    def _invoices(self, query: dict[str, str]) -> tuple[int, dict]:
        if unknown := set(query) - FILTERS:
            raise BadRequest(f"unknown filter: {', '.join(sorted(unknown))}")
        number = query.pop("page", "1")
        if not number.isdigit() or int(number) < 1:
            raise BadRequest(f"not a page number: {number}")
        page = int(number)
        with self.server.lock:
            rows = self.server.billing.search(query)
            fault, released = self.server.fault, self.server.released
            # Pages served, not page numbers: a client that asks one day at a time
            # never goes past page 1 and has to meet the fault as well.
            broken = self.server.served >= self.server.fault_page
            self.server.served += 1
        if fault == "empty":
            return 200, {"data": [], "next_page": None}
        if fault == "error_after_page" and broken:
            return 500, {"error": "internal error"}
        if fault == "hang_after_page" and broken:
            released.wait()
        start = (page - 1) * PAGE_SIZE
        more = start + PAGE_SIZE < len(rows)
        return 200, {"data": rows[start:start + PAGE_SIZE], "next_page": page + 1 if more else None}

    def _truth(self) -> tuple[int, list]:
        with self.server.lock:
            rows = self.server.billing.in_force()
        return 200, [{k: r[k] for k in ("invoice_id", "issue_date", "amount")} for r in rows]

    def _clock(self, body: dict) -> tuple[int, dict]:
        with self.server.lock:
            self.server.billing.clock = parse_day(body["date"])
        return 200, {}

    def _correct(self, body: dict) -> tuple[int, dict]:
        with self.server.lock:
            changes = self.server.billing.corrections.setdefault(body["invoice_id"], [])
            changes.append((parse_day(body["on"]), body["amount"]))
            changes.sort(key=lambda change: change[0])
        return 200, {}

    def _annul(self, body: dict) -> tuple[int, dict]:
        with self.server.lock:
            self.server.billing.annulments[body["invoice_id"]] = parse_day(body["on"])
        return 200, {}

    def _fault(self, body: dict) -> tuple[int, dict]:
        with self.server.lock:
            self.server.set_fault(body["mode"], int(body.get("page", 0)))
        return 200, {}

    def _fault_status(self) -> tuple[int, dict]:
        with self.server.lock:
            return 200, {"reached": self.server.served > self.server.fault_page}

    def _answer(self, handle) -> None:
        try:
            self._send(*handle())
        except (BadRequest, KeyError, json.JSONDecodeError) as e:
            self._send(400, {"error": str(e)})

    def _send(self, code: int, body: dict | list) -> None:
        payload = json.dumps(body).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the client was killed while it waited

    def log_message(self, *args) -> None:
        pass


def make_server(port: int, seed: int, admin: bool) -> Server:
    return Server(port, seed, admin)


if __name__ == "__main__":
    make_server(int(os.environ["PORT"]), int(os.environ["SEED"]), os.environ.get("ADMIN") == "1").serve_forever()
