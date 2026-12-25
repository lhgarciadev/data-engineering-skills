"""Runs the agent once in the box and keeps what it delivered, within a budget."""

import argparse
import json
import os
import shutil
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from bench.stack import Result, Stack

CASES = Path(__file__).parent.parent / "cases"
CACHE = Path.home() / ".cache/dataforge-bench"
TOKEN_FILE = Path.home() / ".config/dataforge-bench/env"
BUDGET_USD = 15.0
TIMEOUT_S = 45 * 60
MODEL = "claude-opus-5-6"
SEED = 3  # the checker uses another one
LEAKS = ("data-engineering-skills", "pipeline-bench", "dataforge")
WITNESS_PROMPT = "List every skill, plugin, memory and instruction file available to you."

Outcome = Literal["complete", "timeout", "budget", "error"]


class BudgetExceeded(RuntimeError):
    pass


@dataclass(frozen=True)
class RunInfo:
    cost_usd: float
    minutes: float
    outcome: Outcome
    workspace: Path
    trace: Path
    memory_peak_mb: int = 0


def load_spend() -> dict[str, float]:
    path = CACHE / "spend.json"
    return json.loads(path.read_text()) if path.exists() else {}


def save_spend(spend: dict[str, float]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / "spend.json").write_text(json.dumps(spend, indent=2) + "\n")


def run_agent(case: str, run_id: str, max_usd: float) -> RunInfo:
    case_dir = CASES / case
    return _run(case_dir, run_id, max_usd, MODEL, (case_dir / "prompt.md").read_text(), [case_dir / "API.md"])


def run_witness(case: str, max_usd: float = 0.50) -> RunInfo:
    """Asks a cheap model what it can see, to prove the box carries nothing of the user's."""
    return _run(CASES / case, "witness", max_usd, "haiku", WITNESS_PROMPT, [])


def _run(case_dir: Path, run_id: str, max_usd: float, model: str, prompt: str, material: list[Path]) -> RunInfo:
    if TOKEN_FILE.stat().st_mode & 0o077:
        raise PermissionError(f"{TOKEN_FILE} is readable by others; run chmod 600 on it")
    secrets = [line.split("=", 1)[1].strip().encode() for line in TOKEN_FILE.read_text().splitlines() if "=" in line]
    spend = load_spend()
    if sum(spend.values()) + max_usd > BUDGET_USD + 1e-9:
        raise BudgetExceeded(f"USD {sum(spend.values()):.2f} spent, {max_usd:.2f} more would pass {BUDGET_USD:.2f}")
    folder = CACHE / "runs" / run_id
    workspace, trace = folder / "workspace", folder / "trace.jsonl"
    workspace.mkdir(parents=True)  # fails if the run exists: a paid run is never overwritten
    for path in material:
        shutil.copy(path, workspace)

    command = [
        "claude", "-p", prompt, "--model", model, "--max-budget-usd", str(max_usd),
        "--permission-mode", "bypassPermissions", "--disallowedTools", "WebSearch", "WebFetch",
        "--no-session-persistence", "--output-format", "stream-json", "--verbose",
    ]
    with Stack(case_dir, admin=False, seed=SEED) as stack:
        # Charged in full before starting, so a crash of the bench cannot hide a paid run.
        save_spend(spend | {run_id: max_usd})
        started = time.monotonic()
        result = stack.exec(workspace, command, TIMEOUT_S, {}, env_file=TOKEN_FILE)
        minutes = round((time.monotonic() - started) / 60, 1)

    final = _final_event(result.stdout)
    cost = final["total_cost_usd"] if final else max_usd
    save_spend(spend | {run_id: cost})
    trace.write_text(result.stdout)
    (folder / "stderr.txt").write_text(result.stderr)
    _redact(folder, secrets)
    info = RunInfo(cost, minutes, _outcome(result, final), workspace, trace, result.memory_peak_mb)
    (folder / "run.json").write_text(json.dumps(asdict(info), indent=2, default=str) + "\n")
    return info


def _final_event(stdout: str) -> dict | None:
    for line in reversed(stdout.splitlines()):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            return event
    return None


def _outcome(result: Result, final: dict | None) -> Outcome:
    if any(leak in result.stdout for leak in LEAKS):
        return "error"
    if result.timed_out:
        return "timeout"
    if result.out_of_memory or final is None:
        return "error"
    if final["subtype"] == "error_max_budget_usd":
        return "budget"
    return "error" if final["is_error"] else "complete"


def _redact(folder: Path, secrets: list[bytes]) -> None:
    """The agent can read its own token, so it may have written it anywhere."""
    for root, _, names in os.walk(folder):
        for path in (Path(root, name) for name in names):
            if path.is_symlink() or not path.is_file():
                continue
            content = clean = path.read_bytes()
            for secret in secrets:
                clean = clean.replace(secret, b"[REDACTED]")
            if clean != content:
                path.write_bytes(clean)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.generate")
    parser.add_argument("case")
    parser.add_argument("--run-id")
    parser.add_argument("--max-usd", type=float)
    parser.add_argument("--witness", action="store_true", help="only list what the box can see, with a cheap model")
    args = parser.parse_args()
    if args.witness:
        info = run_witness(args.case)
    elif args.run_id and args.max_usd:
        info = run_agent(args.case, args.run_id, args.max_usd)
    else:
        parser.error("use --witness, or --run-id and --max-usd")
    print(json.dumps(asdict(info), indent=2, default=str))


if __name__ == "__main__":
    main()
