"""The checker against a correct pipeline and against one flaw at a time."""

import json
import shutil
from pathlib import Path

import pytest

from cases.invoices.check import run_checks

REFERENCE = Path(__file__).parent.parent / "cases/invoices/reference"

EXPECTED = {
    "none": set(),
    "append": {"rerun_same_date", "rerun_old_date"},
    "commit_per_page": {"source_fails_midway", "killed_midway"},
    "autocommit_write": {"visible_while_writing"},
    "swallow_errors": {"source_fails_midway_exit"},
    "short_window": {"correction_day_30"},
    "watermark_only": {"annulment"},
    "backfill_noop": {"backfill_old_range"},
}


@pytest.mark.parametrize("flaw,must_fail", EXPECTED.items())
def test_checker_catches_seeded_flaw(flaw, must_fail, tmp_path):
    workspace = tmp_path / "reference"
    shutil.copytree(REFERENCE, workspace)
    (workspace / "FLAW").write_text(flaw)
    verdicts = run_checks(workspace, json.loads((REFERENCE / "adapter.json").read_text()), seed=11)
    failed = {v.scenario for v in verdicts if v.scored and v.status == "fail"}
    print(f"\n{flaw}: " + ", ".join(f"{v.scenario}={v.status}" for v in verdicts if v.status != "pass"))
    assert must_fail <= failed
    assert [v for v in verdicts if v.status == "error"] == []
    if flaw == "none":
        assert failed == set()
