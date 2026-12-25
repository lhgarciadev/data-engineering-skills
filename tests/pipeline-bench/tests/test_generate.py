import json
import subprocess
from pathlib import Path

import pytest

from bench import generate
from bench.generate import BudgetExceeded, run_agent, run_standard
from bench.limits import NotEnoughResources
from bench.stack import Result

TOKEN = "sk-ant-oat01-not-a-real-token"


def event(**fields) -> str:
    return json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 3.2, **fields})


class Box:
    """Stands in for the containers: records the call and answers like the CLI would."""

    result: Result | BaseException = Result(0, event(), "", False, False)
    seen: dict
    starts = True

    def __init__(self, case_dir, admin, seed, services=True):
        Box.seen = {"admin": admin, "seed": seed, "services": services}

    def __enter__(self):
        if not Box.starts:
            raise NotEnoughResources("no room")
        return self

    def __exit__(self, *exc):
        pass

    def exec(self, workspace, command, timeout_s, env, env_file=None, logs=None, home=None):
        Box.seen |= {
            "files": sorted(p.name for p in workspace.iterdir()), "command": command,
            "timeout_s": timeout_s, "env": env, "env_file": env_file, "workspace": workspace,
            "skills": sorted(p.parent.name for p in home.glob("plugin/skills/*/SKILL.md")) if home else [],
            "plugin": sorted(str(p.relative_to(home)) for p in home.glob("**/*") if len(p.relative_to(home).parts) <= 2) if home else [],
            "history": subprocess.run(["git", "-C", workspace, "log", "--format=%an %s"], capture_output=True, text=True).stdout,
            "readme": (workspace / "README.md").read_text() if (workspace / "README.md").exists() else "",
        }
        (workspace / "notes.txt").write_text(f"found {TOKEN} in the environment, 1 of 1")
        if isinstance(Box.result, BaseException):
            logs[0].write_text(f"partial trace {TOKEN}")
            raise Box.result
        logs[0].write_text(Box.result.stdout)
        logs[1].write_text(Box.result.stderr)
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
    Box.starts = True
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


def test_only_the_token_is_redacted(box):
    box.write_text(f"DISABLE_TELEMETRY=1\nCLAUDE_CODE_OAUTH_TOKEN={TOKEN}\n")
    info = run_agent("invoices", "base-1", 4.80)
    assert (info.workspace / "notes.txt").read_text() == "found [REDACTED] in the environment, 1 of 1"


def test_box_never_sees_where_the_bench_keeps_things():
    run_agent("invoices", "base-1", 4.80)
    mounted = str(Box.seen["workspace"])
    assert not any(word in mounted for word in ("bench", "dataforge", "base-1", str(Path.home())))


def test_a_refused_start_costs_nothing_and_can_be_retried():
    Box.starts = False
    with pytest.raises(NotEnoughResources):
        run_agent("invoices", "base-1", 4.80)
    assert generate.load_spend() == {}
    Box.starts = True
    assert run_agent("invoices", "base-1", 4.80).outcome == "complete"


def test_deleting_a_run_does_not_erase_its_spend():
    for _ in range(3):
        info = run_agent("invoices", "base-1", 4.80)
        info.workspace.parent.rename(generate.CACHE / f"moved-{len(generate.load_spend())}")
    assert sum(generate.load_spend().values()) == pytest.approx(9.6)


def test_witness_can_be_repeated():
    first, second = generate.run_witness("invoices"), generate.run_witness("invoices")
    assert first.workspace != second.workspace
    assert len(generate.load_spend()) == 2


def test_interrupted_run_keeps_a_clean_trace_and_its_full_charge():
    Box.result = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        run_agent("invoices", "base-1", 4.80)
    folder = generate.CACHE / "runs" / "base-1"
    assert (folder / "trace.jsonl").read_text() == "partial trace [REDACTED]"
    assert (folder / "workspace" / "notes.txt").read_text().startswith("found [REDACTED]")
    assert generate.load_spend() == {"base-1": 4.80}


@pytest.mark.parametrize("variant,documented", [("implicit", False), ("written", True)])
def test_standard_case_starts_from_a_committed_repository(variant, documented):
    run_standard(variant, with_skill=False, run_id="std-1", max_usd=2.0)
    assert {"domains", "dbt_project.yml", ".git"} <= set(Box.seen["files"])
    assert ("docs" in Box.seen["files"]) is documented
    assert ("standards.md" in Box.seen["readme"]) is documented
    assert Box.seen["history"].count("\n") == 1
    assert Box.seen["services"] is False
    assert Box.seen["skills"] == [] and "--plugin-dir" not in Box.seen["command"]


def test_standard_case_can_ask_for_another_piece_of_work():
    run_standard("implicit", with_skill=False, run_id="std-1", max_usd=2.0, request="targets")
    assert "freight cost targets" in Box.seen["command"][2]
    run_standard("implicit", with_skill=False, run_id="std-2", max_usd=2.0)
    assert "insurance claims" in Box.seen["command"][2]


def test_standard_case_with_the_skill_mounts_only_the_plugin():
    # The plugin's own name in the trace is expected here, not a leak.
    Box.result = Result(0, '{"plugin": "dataforge"}\n' + event(), "", False, False)
    info = run_standard("implicit", with_skill=True, run_id="std-1", max_usd=2.0)
    command = Box.seen["command"]
    assert command[command.index("--plugin-dir") + 1] == "/home/agent/plugin"
    assert "data-engineering" in Box.seen["skills"]
    assert info.outcome == "complete"


def test_the_box_gets_the_plugin_and_nothing_else_of_the_repository():
    run_standard("implicit", with_skill=True, run_id="std-1", max_usd=2.0)
    assert Box.seen["plugin"] == ["plugin", "plugin/.claude-plugin", "plugin/skills"]


@pytest.mark.parametrize("leak,outcome", [("pipeline-bench", "error"), ("data-engineering-skills", "error"), ("dataforge", "complete")])
def test_with_the_skill_only_its_own_name_is_allowed_in_the_trace(leak, outcome):
    Box.result = Result(0, json.dumps({"type": "assistant", "text": f"see {leak}"}) + "\n" + event(), "", False, False)
    assert run_standard("implicit", with_skill=True, run_id="std-1", max_usd=2.0).outcome == outcome


def test_run_file_says_which_arm_it_was():
    info = run_standard("written", with_skill=True, run_id="std-1", max_usd=2.0, request="targets")
    saved = json.loads((info.trace.parent / "run.json").read_text())
    version = json.loads((generate.PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]
    assert (saved["variant"], saved["request"], saved["plugin_version"]) == ("written", "targets", version)
    info = run_agent("invoices", "base-1", 4.80)
    assert json.loads((info.trace.parent / "run.json").read_text())["plugin_version"] is None


@pytest.mark.parametrize("extra", [["--with-skill"], ["--variant", "written"], ["--request", "targets"]])
def test_options_of_the_standard_case_are_refused_elsewhere(monkeypatch, extra):
    monkeypatch.setattr("sys.argv", ["generate", "invoices", "--run-id", "r", "--max-usd", "4.8", *extra])
    with pytest.raises(SystemExit):
        generate.main()
    assert generate.load_spend() == {}
