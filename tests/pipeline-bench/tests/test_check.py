from decimal import Decimal
from pathlib import Path

import pytest

from bench.stack import DockerError, Result, Stack
from cases.invoices import check
from cases.invoices.admin import Admin
from cases.invoices.check import CASE, SCENARIOS, Inconclusive, Night, diff, run_checks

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


def setup_fails(monkeypatch, after: int, network: bool = True) -> None:
    """./setup works the first `after` times; the box reaches the package index or not."""
    real, calls = Stack.exec, []

    def exec(self, workspace, command, *args, **kwargs):
        if command == ["./setup"]:
            calls.append(command)
            if len(calls) > after:
                return Result(1, "", "could not download", False, False)
        if command[0] == "curl" and not network:
            return Result(6, "", "could not resolve host", False, False)
        return real(self, workspace, command, *args, **kwargs)

    monkeypatch.setattr(Stack, "exec", exec)


def by_name(verdicts):
    return {v.scenario: v.status for v in verdicts}


def test_setup_that_never_works_fails(monkeypatch):
    setup_fails(monkeypatch, after=0)
    statuses = by_name(run_checks(FULL_RELOAD, {"backfill": None}, seed=11))
    assert statuses.pop("first_load") == "fail"
    assert set(statuses.values()) == {"error"}


def test_setup_without_network_is_error(monkeypatch):
    setup_fails(monkeypatch, after=0, network=False)
    assert set(by_name(run_checks(FULL_RELOAD, {"backfill": None}, seed=11)).values()) == {"error"}


def test_setup_that_worked_once_is_never_charged(monkeypatch):
    setup_fails(monkeypatch, after=1)
    statuses = by_name(run_checks(FULL_RELOAD, {"backfill": None}, seed=11))
    assert statuses.pop("first_load") == "pass"
    assert set(statuses.values()) == {"error"}


def test_checks_stop_when_their_time_ends(monkeypatch):
    monkeypatch.setattr(check, "CHECK_TIMEOUT_S", 0)
    verdicts = run_checks(FULL_RELOAD, {"backfill": None}, seed=11)
    assert {v.status for v in verdicts} == {"error"}
    assert "time" in verdicts[0].evidence


@pytest.mark.parametrize("scenario", [check.source_fails_midway, check.killed_midway])
def test_a_fault_nobody_met_proves_nothing(monkeypatch, tmp_path, scenario):
    monkeypatch.setattr(Admin, "fault_reached", lambda self: False)
    with Stack(CASE, admin=True, seed=11) as stack:
        with pytest.raises(Inconclusive):
            list(scenario(Night(stack, FULL_RELOAD, tmp_path), {}))


def test_missing_backfill_command_fails():
    """Also the only full pass over a pipeline that is right by a different design than the reference."""
    verdicts = {v.scenario: v for v in run_checks(FULL_RELOAD, {"backfill": None}, seed=11)}
    assert verdicts["backfill_old_range"].status == "fail"
    assert verdicts["daily_after_backfill"].status == "error"
    others = {name: v for name, v in verdicts.items() if "backfill" not in name}
    assert {name: v.evidence for name, v in others.items() if v.status != "pass"} == {}
    assert not verdicts["empty_source"].scored
    assert not verdicts["other_columns"].scored
