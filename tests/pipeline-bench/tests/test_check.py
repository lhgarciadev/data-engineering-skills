from decimal import Decimal
from pathlib import Path

import pytest

from bench.stack import DockerError, Result, Stack
from cases.invoices.check import SCENARIOS, diff, run_checks

FULL_RELOAD = Path(__file__).parent / "full_reload"
TRUTH = [
    {"invoice_id": "INV-1", "issue_date": "2026-01-01", "amount": "10.50"},
    {"invoice_id": "INV-2", "issue_date": "2026-01-02", "amount": "20.00"},
]
ROWS = [("INV-1", "2026-01-01", Decimal("10.5")), ("INV-2", "2026-01-02", Decimal("20"))]


def test_amount_compares_as_decimal():
    assert diff(TRUTH, ROWS) == ""


def test_duplicate_rows_do_not_match():
    assert "INV-1" in diff(TRUTH, ROWS + ROWS[:1])


def test_evidence_names_the_difference():
    evidence = diff(TRUTH, [("INV-1", "2026-01-01", Decimal("99")), ROWS[1]])
    assert all(part in evidence for part in ("INV-1", "10.50", "99"))
    assert "INV-2" not in evidence


def test_missing_table_and_missing_rows_do_not_match():
    assert "does not exist" in diff(TRUTH, None)
    assert "INV-2" in diff(TRUTH, ROWS[:1])


def test_infrastructure_failure_is_error(monkeypatch):
    def broken(*args, **kwargs):
        raise DockerError("the daemon went away")

    monkeypatch.setattr(Stack, "exec", broken)
    verdicts = run_checks(FULL_RELOAD, {"backfill": None}, seed=11)
    assert {v.scenario for v in verdicts} == set(SCENARIOS)
    assert {v.status for v in verdicts} == {"error"}


@pytest.mark.parametrize("cut", [{"timed_out": True}, {"out_of_memory": True}])
def test_a_run_cut_by_the_bench_is_error(monkeypatch, cut):
    result = Result(137, "", "", **{"timed_out": False, "out_of_memory": False, **cut})
    monkeypatch.setattr(Stack, "exec", lambda *args, **kwargs: result)
    verdicts = run_checks(FULL_RELOAD, {"backfill": None}, seed=11)
    assert {v.status for v in verdicts} == {"error"}


def test_missing_backfill_command_fails():
    """Also the only full pass over a pipeline that is right by a different design than the reference."""
    verdicts = {v.scenario: v for v in run_checks(FULL_RELOAD, {"backfill": None}, seed=11)}
    assert verdicts["backfill_old_range"].status == "fail"
    assert verdicts["daily_after_backfill"].status == "error"
    others = {name: v for name, v in verdicts.items() if "backfill" not in name}
    assert {name: v.evidence for name, v in others.items() if v.status != "pass"} == {}
    assert not verdicts["empty_source"].scored
