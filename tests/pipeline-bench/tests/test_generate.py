import json
from pathlib import Path

import pytest

from bench import generate
from bench.generate import BudgetExceeded, run_agent
from bench.stack import Result

TOKEN = "sk-ant-oat01-not-a-real-token"


def event(**fields) -> str:
    return json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 3.2, **fields})


class Box:
    """Stands in for the containers: records the call and answers like the CLI would."""

    result = Result(0, event(), "", False, False)
    seen: dict

    def __init__(self, case_dir, admin, seed):
        Box.seen = {"admin": admin, "seed": seed}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def exec(self, workspace, command, timeout_s, env, env_file=None, **_):
        Box.seen |= {
            "files": sorted(p.name for p in workspace.iterdir()), "command": command,
            "timeout_s": timeout_s, "env": env, "env_file": env_file,
        }
        (workspace / "notes.txt").write_text(f"found {TOKEN} in the environment")
        return Box.result


@pytest.fixture(autouse=True)
def box(tmp_path, monkeypatch):
    secret = tmp_path / "env"
    secret.write_text(f"CLAUDE_CODE_OAUTH_TOKEN={TOKEN}\n")
    secret.chmod(0o600)
    monkeypatch.setattr(generate, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(generate, "TOKEN_FILE", secret)
    monkeypatch.setattr(generate, "Stack", Box)
    Box.result = Result(0, event(), "", False, False)
    return secret


def test_agent_sees_only_prompt_material():
    run_agent("invoices", "base-1", 4.80)
    assert Box.seen["files"] == ["API.md"]
    assert Box.seen["admin"] is False
    assert Box.seen["seed"] == 3
    assert Box.seen["env"] == {}


def test_command_has_the_limits_of_the_pilot():
    run_agent("invoices", "base-1", 4.80)
    line = " ".join(Box.seen["command"])
    assert "--model claude-opus-5-6" in line
    assert "--max-budget-usd 4.8" in line
    assert "--disallowedTools WebSearch WebFetch" in line
    assert Box.seen["timeout_s"] == 45 * 60


def test_refuses_when_budget_would_exceed_15():
    generate.save_spend({"earlier": 10.50})
    with pytest.raises(BudgetExceeded):
        run_agent("invoices", "base-3", 4.80)
    assert not (generate.CACHE / "runs" / "base-3").exists()


def test_the_whole_pilot_fits_the_budget():
    generate.save_spend({"witness": 0.50, "base-1": 4.80, "base-2": 4.80})
    run_agent("invoices", "base-3", 4.80)


def test_spend_is_recorded_and_a_run_is_not_repeated():
    info = run_agent("invoices", "base-1", 4.80)
    assert info.cost_usd == 3.2
    assert generate.load_spend() == {"base-1": 3.2}
    with pytest.raises(FileExistsError):
        run_agent("invoices", "base-1", 4.80)


@pytest.mark.parametrize(
    "result,outcome,cost",
    [
        (Result(0, event(), "", False, False), "complete", 3.2),
        (Result(1, event(subtype="error_max_budget_usd", is_error=True, total_cost_usd=4.81), "", False, False), "budget", 4.81),
        (Result(1, event(is_error=True, total_cost_usd=0), "", False, False), "error", 0),
        # Cut before the final event: the cost is unknown, so the whole cap counts as spent.
        (Result(137, '{"type": "assistant"}\n{"type": "res', "", True, False), "timeout", 4.80),
        (Result(137, "", "", False, True), "error", 4.80),
    ],
)
def test_outcomes(result, outcome, cost):
    Box.result = result
    info = run_agent("invoices", "base-1", 4.80)
    assert (info.outcome, info.cost_usd) == (outcome, cost)


@pytest.mark.parametrize("leak", ["data-engineering-skills", "pipeline-bench", "dataforge"])
def test_trace_leak_is_detected(leak):
    Box.result = Result(0, json.dumps({"type": "assistant", "text": f"see {leak}"}) + "\n" + event(), "", False, False)
    assert run_agent("invoices", "base-1", 4.80).outcome == "error"


def test_token_never_written():
    Box.result = Result(0, json.dumps({"text": TOKEN}) + "\n" + event(), f"warning {TOKEN}", False, False)
    info = run_agent("invoices", "base-1", 4.80)
    assert Box.seen["env_file"] == generate.TOKEN_FILE
    written = [p for p in generate.CACHE.rglob("*") if p.is_file()]
    assert info.trace in written and info.workspace / "notes.txt" in written
    assert [p for p in written if TOKEN in p.read_text()] == []


def test_token_file_must_be_private(box):
    box.chmod(0o644)
    with pytest.raises(PermissionError):
        run_agent("invoices", "base-1", 4.80)
