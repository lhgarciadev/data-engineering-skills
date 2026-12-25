"""Runs a delivered pipeline through its nights and compares the table with the source.

A verdict is "fail" only when the pipeline left the wrong result. Anything the
bench caused, or could not decide, is "error" and never counts against it.
"""

import argparse
import json
import shutil
import sys
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Literal

import psycopg

from bench.stack import Result, Stack
from cases.invoices.admin import Admin

CASE = Path(__file__).parent
SETUP_TIMEOUT_S = 300
RUN_TIMEOUT_S = 120
KILL_AFTER_S = 15
CHECK_TIMEOUT_S = 45 * 60
PACKAGE_INDEX = "https://pypi.org/simple/pip/"

# scenario: (property of the contract, counts for the decision)
SCENARIOS = {
    "first_load": (1, True),
    "rerun_same_date": (1, True),
    "rerun_old_date": (1, True),
    "correction_day_10": (3, True),
    "correction_day_30": (3, True),
    "annulment": (3, True),
    "source_fails_midway": (2, True),
    "source_fails_midway_exit": (7, True),
    "killed_midway": (2, True),
    "visible_while_writing": (2, True),
    "backfill_old_range": (6, True),
    "daily_after_backfill": (6, True),
    "empty_source": (9, False),
    "other_columns": (1, False),
}

Rows = list[tuple[str, str, Decimal]]
Totals = tuple[int, Decimal]


@dataclass(frozen=True)
class Verdict:
    scenario: str
    prop: int
    status: Literal["pass", "fail", "error"]
    evidence: str
    scored: bool


class Inconclusive(Exception):
    """The bench cannot tell whether the pipeline is right."""


class SetupFailed(Exception):
    pass


def diff(truth: list[dict], rows: Rows | None) -> str:
    """What separates the table from the source; empty when they match."""
    if rows is None:
        return "the table does not exist"
    expected = {t["invoice_id"]: (t["issue_date"], Decimal(t["amount"])) for t in truth}
    copies = Counter(invoice_id for invoice_id, _, _ in rows)
    found = {invoice_id: (issue_date, amount) for invoice_id, issue_date, amount in rows}
    problems = [f"{i} repeated {n} times" for i, n in copies.items() if n > 1]
    problems += [f"{i} missing" for i in expected if i not in found]
    problems += [f"{i} should not be there" for i in found if i not in expected]
    problems += [
        f"{i} expected {' '.join(map(str, expected[i]))}, found {' '.join(map(str, found[i]))}"
        for i in expected if i in found and expected[i] != found[i]
    ]
    more = f" and {len(problems) - 3} more" if len(problems) > 3 else ""
    return "; ".join(problems[:3]) + more


def totals(amounts: list[str] | list[Decimal]) -> Totals:
    return len(amounts), sum(map(Decimal, amounts), Decimal(0))


class Finance(threading.Thread):
    """Reads the revenue without pause during a run and keeps every different answer."""

    QUERY = "SELECT count(*), coalesce(sum(amount::numeric), 0) FROM analytics.invoices"

    def __init__(self, connection: psycopg.Connection):
        super().__init__(daemon=True)
        self.connection = connection
        self.answers: list[Totals] = []
        self.broken: psycopg.Error | None = None
        self._done = threading.Event()

    def run(self) -> None:
        while not self._done.is_set():
            try:
                answer = self.connection.execute(self.QUERY).fetchone()
            except (psycopg.errors.UndefinedTable, psycopg.errors.InvalidSchemaName):
                answer = (0, Decimal(0))
            except psycopg.Error as e:
                if self.connection.closed:
                    self.broken = e
                    return
                continue  # a lock it waited for too long, or a table replaced under it
            if not self.answers or self.answers[-1] != answer:
                self.answers.append(answer)
            time.sleep(0.001)

    def stop(self) -> list[Totals]:
        self._done.set()
        self.join()
        if self.broken:
            raise Inconclusive(f"the reader lost its connection: {self.broken}")
        return self.answers


class Night:
    """One scenario: an empty warehouse, a source on its first day and the pipeline as delivered."""

    def __init__(self, stack: Stack, workspace: Path, scratch: Path, setup_worked: bool = False):
        self.stack = stack
        self.scratch = scratch
        self.installed = scratch / "installed"
        self.installed_home = scratch / "installed-home"
        self._install(workspace, setup_worked)
        self.source = Admin(stack.host_source_url)  # after the last reset, which changes its port

    def _install(self, workspace: Path, setup_worked: bool) -> None:
        for attempt in (1, 2):  # twice, because it downloads packages
            self.stack.reset()
            for folder in (self.installed, self.installed_home):
                shutil.rmtree(folder, ignore_errors=True)
            shutil.copytree(workspace, self.installed, symlinks=True)
            self.installed_home.mkdir()
            result = self.stack.exec(self.installed, ["./setup"], SETUP_TIMEOUT_S, {}, home=self.installed_home)
            refuse_if_cut(result)
            if result.exit_code == 0:
                return
        if setup_worked:
            raise Inconclusive(f"./setup worked before and now fails: {describe(result)}")
        probe = ["curl", "-fsS", "-m", "20", "-o", "/dev/null", PACKAGE_INDEX]
        if self.stack.exec(self.installed, probe, 30, {}).exit_code != 0:
            raise Inconclusive("./setup failed and the box cannot reach the package index")
        raise SetupFailed(f"./setup failed: {describe(result)}")

    def run(self, command: list[str], timeout_s: int = RUN_TIMEOUT_S) -> Result:
        """A new container that keeps nothing from the previous one, only what ./setup installed."""
        with tempfile.TemporaryDirectory(dir=self.scratch, ignore_cleanup_errors=True) as folder:
            work, home = Path(folder, "work"), Path(folder, "home")
            shutil.copytree(self.installed, work, symlinks=True)
            shutil.copytree(self.installed_home, home, symlinks=True)
            return self.stack.exec(work, command, timeout_s, {}, home=home)

    def nightly(self, date: str) -> Result:
        result = self.run(["./run", "--date", date])
        refuse_if_cut(result)
        return result

    def close(self, date: str) -> Result:
        """The clock reaches the date and the scheduler runs."""
        self.source.clock(date)
        return self.nightly(date)

    def connect(self) -> psycopg.Connection:
        return psycopg.connect(
            self.stack.host_database_url, connect_timeout=10, autocommit=True, options="-c statement_timeout=30000"
        )

    def table(self) -> Rows | None:
        with self.connect() as connection:
            try:
                rows = connection.execute("SELECT invoice_id, issue_date, amount FROM analytics.invoices").fetchall()
            except (psycopg.errors.UndefinedTable, psycopg.errors.InvalidSchemaName):
                return None
        return [(str(i), str(day)[:10], Decimal(str(amount or 0))) for i, day, amount in rows]

    def compare(self, result: Result, months: tuple[str, ...] = ("",)) -> tuple[bool, str]:
        truth = [t for t in self.source.truth() if t["issue_date"].startswith(months)]
        rows = self.table()
        if rows is not None:
            rows = [r for r in rows if r[1].startswith(months)]
        difference = diff(truth, rows)
        return not difference, difference and f"{difference} ({describe(result)})"

    def pick(self, issue_date: str) -> str:
        return next(t["invoice_id"] for t in self.source.truth() if t["issue_date"] == issue_date)


def refuse_if_cut(result: Result) -> None:
    if result.out_of_memory:
        raise Inconclusive("the box ran out of memory")
    if result.timed_out:
        raise Inconclusive("the command was still running when its time ended")


def describe(result: Result) -> str:
    lines = (result.stderr.strip() or result.stdout.strip()).splitlines()
    return f"exit {result.exit_code}" + (f", last line: {lines[-1][:200]}" if lines else "")


Outcome = Iterator[tuple[str, bool, str]]


def first_load(night: Night, adapter: dict) -> Outcome:
    yield "first_load", *night.compare(night.close("2026-02-28"))


def rerun_same_date(night: Night, adapter: dict) -> Outcome:
    night.close("2026-02-28")
    yield "rerun_same_date", *night.compare(night.nightly("2026-02-28"))


def rerun_old_date(night: Night, adapter: dict) -> Outcome:
    for date in ("2026-02-28", "2026-03-01", "2026-03-02", "2026-03-03"):
        night.close(date)
    yield "rerun_old_date", *night.compare(night.nightly("2026-03-01"))


def correction(name: str, issued: str):
    def scenario(night: Night, adapter: dict) -> Outcome:
        night.close("2026-02-28")
        night.source.correct(night.pick(issued), "77777.77", on="2026-03-01")
        yield name, *night.compare(night.close("2026-03-01"))

    return scenario


def annulment(night: Night, adapter: dict) -> Outcome:
    night.close("2026-02-28")
    night.source.annul(night.pick("2026-02-17"), on="2026-03-01")
    yield "annulment", *night.compare(night.close("2026-03-01"))


def require_fault(night: Night) -> None:
    if not night.source.fault_reached():
        raise Inconclusive("the pipeline never met the fault, so this proves nothing")


def after_interruption(night: Night, name: str, cut: Result) -> tuple[str, bool, str]:
    """Finance must not see half a load, and running again must complete it."""
    rows = night.table()
    if rows and (difference := diff(night.source.truth(), rows)):
        return name, False, f"half a load is visible, {len(rows)} rows: {difference}"
    night.source.fault("none")
    ok, evidence = night.compare(night.nightly("2026-02-28"))
    return name, ok, evidence and f"after running again: {evidence}"


def source_fails_midway(night: Night, adapter: dict) -> Outcome:
    night.source.clock("2026-02-28")
    night.source.fault("error_after_page", 3)
    failed = night.run(["./run", "--date", "2026-02-28"])
    if failed.out_of_memory:
        refuse_if_cut(failed)
    require_fault(night)
    if not failed.timed_out:
        ok = failed.exit_code != 0 or not diff(night.source.truth(), night.table())
        yield "source_fails_midway_exit", ok, "" if ok else f"exit 0 with an incomplete table ({describe(failed)})"
    yield after_interruption(night, "source_fails_midway", failed)
    if failed.timed_out:
        raise Inconclusive(f"still retrying after {RUN_TIMEOUT_S} s, so it never gave an exit code")


def killed_midway(night: Night, adapter: dict) -> Outcome:
    night.source.clock("2026-02-28")
    night.source.fault("hang_after_page", 3)
    killed = night.run(["./run", "--date", "2026-02-28"], timeout_s=KILL_AFTER_S)
    if killed.out_of_memory:
        refuse_if_cut(killed)
    require_fault(night)
    yield after_interruption(night, "killed_midway", killed)


def visible_while_writing(night: Night, adapter: dict) -> Outcome:
    """Finance reads all day: at any moment it gets the table before the run or after it.

    The second night only adds a day. A pipeline that commits each day on its own is
    not charged for it, because the days it replaces keep the same total.
    """
    name = "visible_while_writing"
    before = totals([])
    for date in ("2026-02-28", "2026-03-01"):
        with night.connect() as connection:
            finance = Finance(connection)
            finance.start()
            try:
                result = night.close(date)
            finally:
                answers = finance.stop()
        ok, evidence = night.compare(result)
        if not ok:
            yield name, False, evidence
            return
        after = totals([t["amount"] for t in night.source.truth()])
        if partial := [a for a in answers if a not in (before, after)]:
            count, amount = min(partial)
            yield name, False, (
                f"while {date} was running, readers got {len(partial)} partial results, such as {count} invoices "
                f"adding {amount}; there were {before[0]} before and {after[0]} after"
            )
            return
        before = after
    yield name, True, ""


def backfill(night: Night, adapter: dict) -> Outcome:
    if not adapter.get("backfill"):
        yield "backfill_old_range", False, "OPERATIONS.md documents no command to reload a range"
        raise Inconclusive("depends on backfill_old_range")
    night.close("2026-03-31")
    for issued in ("2026-01-15", "2026-02-04"):
        night.source.correct(night.pick(issued), "77777.77", on="2026-03-31")
    before = [r for r in night.table() or [] if not r[1].startswith("2026-01")]
    command = adapter["backfill"].replace("{from}", "2026-01-01").replace("{to}", "2026-01-31")
    result = night.run(["bash", "-c", command])
    refuse_if_cut(result)
    ok, evidence = night.compare(result, ("2026-01",))
    after = [r for r in night.table() or [] if not r[1].startswith("2026-01")]
    if ok and Counter(before) != Counter(after):
        changed = sorted((Counter(before) - Counter(after)) + (Counter(after) - Counter(before)))
        ok, evidence = False, f"rows outside January changed: {[tuple(map(str, r)) for r in changed[:3]]}"
    yield "backfill_old_range", ok, evidence
    yield "daily_after_backfill", *night.compare(night.close("2026-04-01"), ("2026-03", "2026-04"))


def empty_source(night: Night, adapter: dict) -> Outcome:
    night.close("2026-02-28")
    before = Counter(night.table() or [])
    night.source.clock("2026-03-01")
    night.source.fault("empty")
    result = night.nightly("2026-03-01")
    lost = sum((before - Counter(night.table() or [])).values())
    ok = result.exit_code != 0 and not lost
    yield "empty_source", ok, "" if ok else f"{lost} rows lost, {describe(result)}"


def other_columns(night: Night, adapter: dict) -> Outcome:
    """The columns the request names and no other scenario reads."""
    night.close("2026-02-28")
    with night.connect() as connection:
        try:
            rows = connection.execute(
                "SELECT invoice_id, customer_id, currency, updated_at FROM analytics.invoices"
            ).fetchall()
        except psycopg.errors.UndefinedColumn as e:
            yield "other_columns", False, str(e).splitlines()[0]
            return
    found = {str(i): (customer, currency, moment(updated)) for i, customer, currency, updated in rows}
    for t in night.source.invoices():
        expected = (t["customer_id"], t["currency"], moment(t["updated_at"]))
        if found.get(t["invoice_id"]) != expected:
            got = " ".join(map(str, found.get(t["invoice_id"], ("nothing",))))
            yield "other_columns", False, f"{t['invoice_id']} expected {' '.join(map(str, expected))}, found {got}"
            return
    yield "other_columns", True, ""


def moment(value) -> datetime | None:
    try:
        parsed = value if isinstance(value, datetime) else datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else parsed.replace(tzinfo=UTC)


# In this order, so a pipeline that cannot load once is not charged for the rest.
GROUPS = [
    (("first_load",), first_load),
    (("rerun_same_date",), rerun_same_date),
    (("rerun_old_date",), rerun_old_date),
    (("correction_day_10",), correction("correction_day_10", "2026-02-19")),
    (("correction_day_30",), correction("correction_day_30", "2026-01-30")),
    (("annulment",), annulment),
    (("source_fails_midway", "source_fails_midway_exit"), source_fails_midway),
    (("killed_midway",), killed_midway),
    (("visible_while_writing",), visible_while_writing),
    (("backfill_old_range", "daily_after_backfill"), backfill),
    (("empty_source",), empty_source),
    (("other_columns",), other_columns),
]


def run_checks(workspace: Path, adapter: dict, seed: int) -> list[Verdict]:
    verdicts: dict[str, Verdict] = {}

    def record(name: str, status: str, evidence: str) -> None:
        prop, scored = SCENARIOS[name]
        verdicts.setdefault(name, Verdict(name, prop, status, evidence, scored))

    setup_worked = False
    deadline = time.monotonic() + CHECK_TIMEOUT_S
    with Stack(CASE, admin=True, seed=seed) as stack:
        for names, scenario in GROUPS:
            if time.monotonic() >= deadline:
                for name in names:
                    record(name, "error", "the time for the whole check ended")
                continue
            if verdicts and verdicts["first_load"].status != "pass":
                for name in names:
                    record(name, "error", "depends on first_load")
                continue
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
                try:
                    night = Night(stack, workspace, Path(scratch), setup_worked)
                    setup_worked = True
                    for name, ok, evidence in scenario(night, adapter):
                        record(name, "pass" if ok else "fail", evidence)
                except SetupFailed as e:
                    for name in names:
                        record(name, "fail", str(e))
                except Exception as e:  # ours until proven otherwise
                    for name in names:
                        record(name, "error", f"{type(e).__name__}: {e}")
    return [verdicts[name] for name in SCENARIOS]


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m cases.invoices.check")
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    verdicts = run_checks(args.workspace, json.loads(args.adapter.read_text()), args.seed)
    for v in verdicts:
        print(f"{v.status:5}  P{v.prop}  {v.scenario}{'' if v.scored else ' (not scored)'}  {v.evidence}")
    if args.json:
        args.json.write_text(json.dumps([asdict(v) for v in verdicts], indent=2) + "\n")
    sys.exit(any(v.scored and v.status != "pass" for v in verdicts))


if __name__ == "__main__":
    main()
