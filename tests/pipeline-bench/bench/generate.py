"""Runs the agent once in the box and keeps what it delivered, within a budget."""

import argparse
import json
import os
import shutil
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from bench.stack import Result, Stack

CASES = Path(__file__).parent.parent / "cases"
CACHE = Path.home() / ".cache/dataforge-bench"
TOKEN_FILE = Path.home() / ".config/dataforge-bench/env"
TOKEN_NAME = "CLAUDE_CODE_OAUTH_TOKEN"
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
    return _run(CASES / case, _unused("witness", os.listdir(CACHE / "runs") if (CACHE / "runs").exists() else []), max_usd, "haiku", WITNESS_PROMPT, [])


def _unused(name: str, taken) -> str:
    """The name, or the first numbered variant nobody took."""
    candidate, number = name, 1
    while candidate in taken:
        number += 1
        candidate = f"{name}-{number}"
    return candidate


def _read_token() -> bytes:
    if TOKEN_FILE.stat().st_mode & 0o077:
        raise PermissionError(f"{TOKEN_FILE} is readable by others; run chmod 600 on it")
    for line in TOKEN_FILE.read_text().splitlines():
        name, _, value = line.partition("=")
        if name.strip() == TOKEN_NAME and value.strip():
            return value.strip().encode()
    raise ValueError(f"{TOKEN_FILE} has no {TOKEN_NAME}")


def _run(case_dir: Path, run_id: str, max_usd: float, model: str, prompt: str, material: list[Path]) -> RunInfo:
    token = _read_token()
    spend = load_spend()
    if sum(spend.values()) + max_usd > BUDGET_USD + 1e-9:
        raise BudgetExceeded(f"USD {sum(spend.values()):.2f} spent, {max_usd:.2f} more would pass {BUDGET_USD:.2f}")
    folder = CACHE / "runs" / run_id
    if folder.exists():
        raise FileExistsError(f"{folder} exists; a paid run is never overwritten")
    charge = _unused(run_id, spend)  # a deleted folder does not give its money back

    command = [
        "claude", "-p", prompt, "--model", model, "--max-budget-usd", str(max_usd),
        "--permission-mode", "bypassPermissions", "--disallowedTools", "WebSearch", "WebFetch",
        "--no-session-persistence", "--output-format", "stream-json", "--verbose",
    ]
    # The box can see the path of its mount, so it works in a folder that says nothing.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
        workspace = Path(scratch, "work")
        workspace.mkdir()
        for path in material:
            shutil.copy(path, workspace)
        with Stack(case_dir, admin=False, seed=SEED) as stack:
            folder.mkdir(parents=True)
            trace = folder / "trace.jsonl"
            # Charged in full before starting, so a crash of the bench cannot hide a paid run.
            save_spend(spend | {charge: max_usd})
            started = time.monotonic()
            try:
                result = stack.exec(workspace, command, TIMEOUT_S, {}, env_file=TOKEN_FILE,
                                    logs=(trace, folder / "stderr.txt"))
            finally:
                _keep(workspace, folder)
                _redact(folder, token)
            minutes = round((time.monotonic() - started) / 60, 1)

    final = _final_event(result.stdout)
    cost = final["total_cost_usd"] if final else max_usd
    save_spend(spend | {charge: cost})
    info = RunInfo(cost, minutes, _outcome(result, final), folder / "workspace", trace, result.memory_peak_mb)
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


def _keep(workspace: Path, folder: Path) -> None:
    try:
        shutil.copytree(workspace, folder / "workspace", symlinks=True)
    except shutil.Error as error:  # a socket or a pipe; the rest is already copied
        (folder / "not-copied.txt").write_text(str(error))


def _redact(folder: Path, token: bytes) -> None:
    """The agent can read its own token, so it may have written it anywhere."""
    for root, _, names in os.walk(folder):
        for path in (Path(root, name) for name in names):
            if path.is_symlink() or not path.is_file():
                continue
            content = path.read_bytes()
            if token in content:
                path.write_bytes(content.replace(token, b"[REDACTED]"))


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
