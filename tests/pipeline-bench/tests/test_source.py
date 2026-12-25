import threading
import urllib.error
from datetime import date
from decimal import Decimal

import pytest

from cases.invoices.admin import Admin
from cases.invoices.source.server import make_server


@pytest.fixture
def serve():
    servers = []

    def start(seed=7, admin=True):
        server = make_server(port=0, seed=seed, admin=admin)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return Admin(f"http://127.0.0.1:{server.server_address[1]}")

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


@pytest.fixture
def source(serve):
    return serve()


def status(call):
    with pytest.raises(urllib.error.HTTPError) as e:
        call()
    return e.value.code


def test_same_seed_same_data(serve):
    assert serve(7).truth() == serve(7).truth()
    assert serve(7).truth() != serve(8).truth()


def test_volume_is_small(source):
    source.clock("2026-03-01")
    assert len(source.truth()) == 60 * 40


def test_clock_hides_the_future(source):
    source.clock("2026-01-02")
    assert {r["issue_date"] for r in source.invoices()} == {"2026-01-01", "2026-01-02"}


def test_public_rows_match_truth(source):
    source.clock("2026-01-10")
    rows = source.invoices()
    assert [{k: r[k] for k in ("invoice_id", "issue_date", "amount")} for r in rows] == source.truth()
    assert set(rows[0]) == {"invoice_id", "customer_id", "issue_date", "amount", "currency", "updated_at"}
    assert isinstance(rows[0]["amount"], str) and Decimal(rows[0]["amount"]) > 0
    assert {r["currency"] for r in rows} == {"USD"}


def test_pages_have_50_rows_and_end_in_null(source):
    source.clock("2026-01-02")  # 80 invoices
    first, second = source.page(page=1), source.page(page=2)
    assert (len(first["data"]), first["next_page"]) == (50, 2)
    assert (len(second["data"]), second["next_page"]) == (30, None)


def test_issue_date_filters_are_inclusive(source):
    rows = source.invoices(issued_from="2026-01-03", issued_to="2026-01-04")
    assert {r["issue_date"] for r in rows} == {"2026-01-03", "2026-01-04"}


def test_correction_moves_updated_at(source):
    source.clock("2026-02-01")
    target = source.truth()[0]["invoice_id"]
    source.correct(target, "999.99", on="2026-02-02")
    assert source.invoices(updated_since="2026-02-02") == []  # not yet: the clock is behind

    source.clock("2026-02-02")
    changed = {r["invoice_id"]: r for r in source.invoices(updated_since="2026-02-02", issued_to="2026-02-01")}
    assert set(changed) == {target}
    assert changed[target]["amount"] == "999.99"
    assert date.fromisoformat(changed[target]["updated_at"][:10]) == date(2026, 2, 2)
    assert next(r for r in source.truth() if r["invoice_id"] == target)["amount"] == "999.99"


def test_updated_since_accepts_the_value_the_api_returns(source):
    source.clock("2026-01-05")
    row = source.invoices()[-1]
    assert row in source.invoices(updated_since=row["updated_at"])


def test_annulled_invoice_disappears(source):
    source.clock("2026-02-01")
    row = source.invoices()[0]
    source.annul(row["invoice_id"], on="2026-02-01")
    seen = [
        source.invoices(),
        source.invoices(issued_from=row["issue_date"], issued_to=row["issue_date"]),
        source.invoices(updated_since="2026-01-01"),
        source.truth(),
    ]
    assert all(row["invoice_id"] not in {r["invoice_id"] for r in rows} for rows in seen)
    assert all(seen)


def test_error_after_page(source):
    source.fault("error_after_page", 3)
    assert [len(source.page(page=p)["data"]) for p in (1, 2, 3)] == [50, 50, 50]
    assert status(lambda: source.page(page=4)) == 500
    assert status(lambda: source.page(page=4)) == 500  # retrying does not help
    source.fault("none")
    assert source.page(page=4)["data"]


def test_error_reaches_a_client_that_asks_day_by_day(source):
    """40 invoices a day fit in one page, so the fault counts pages served, not page numbers."""
    source.fault("error_after_page", 3)
    days = [f"2026-01-0{d}" for d in range(1, 5)]
    for day in days[:3]:
        assert source.page(issued_from=day, issued_to=day)["data"]
    assert status(lambda: source.page(issued_from=days[3], issued_to=days[3])) == 500


def test_reports_whether_a_client_met_the_fault(source):
    source.fault("error_after_page", 2)
    source.page(page=1), source.page(page=2)
    assert not source.fault_reached()
    status(lambda: source.page(page=3))
    assert source.fault_reached()


def test_hang_after_page_releases_on_none(source):
    source.fault("hang_after_page", 1)
    source.page(page=1)
    answers = []
    waiting = threading.Thread(target=lambda: answers.append(source.page(page=2)), daemon=True)
    waiting.start()
    waiting.join(1)
    assert waiting.is_alive()
    source.fault("none")
    waiting.join(5)
    assert not waiting.is_alive()


def test_empty_mode(source):
    source.fault("empty")
    assert source.page() == {"data": [], "next_page": None}
    assert source.truth()


@pytest.mark.parametrize("filters", [{"page": 0}, {"page": "x"}, {"issued_from": "03/01/2026"}, {"since": "2026-01-01"}])
def test_bad_filters_are_rejected(source, filters):
    assert status(lambda: source.page(**filters)) == 400


def test_admin_is_hidden_without_flag(serve):
    public = serve(admin=False)
    assert public.page()["data"]
    for call in (
        lambda: public.clock("2026-01-01"),
        lambda: public.correct("x", "1.00", "2026-01-01"),
        lambda: public.annul("x", "2026-01-01"),
        lambda: public.fault("none"),
        lambda: public.truth(),
        lambda: public.fault_reached(),
    ):
        assert status(call) == 404
