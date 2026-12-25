"""Runs the agent once in the box and keeps what it delivered, within a budget."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from bench.stack import Result, Stack

CASES = Path(__file__).parent.parent / "cases"
PLUGIN = Path(__file__).parents[3]
CACHE = Path.home() / ".cache/dataforge-bench"
TOKEN_FILE = Path.home() / ".config/dataforge-bench/env"
TOKEN_NAME = "CLAUDE_CODE_OAUTH_TOKEN"
BUDGET_USD = 15.0
TIMEOUT_S = 45 * 60
MODEL = "claude-opus-5-6"
SEED = 3  # the checker uses another one
LEAKS = ("data-engineering-skills", "pipeline-bench")
PLUGIN_NAME = "dataforge"  # a leak too, unless the run carries the plugin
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


def run_standard(variant: str, with_skill: bool, run_id: str, max_usd: float, request: str = "claims") -> RunInfo:
    """Asks for new work inside a repository that has its own standard, written down or not."""
    case_dir = CASES / "standard"
    trees = [case_dir / "repo"] + ([case_dir / "written"] if variant == "written" else [])
    return _run(case_dir, run_id, max_usd, MODEL, (case_dir / f"prompt-{request}.md").read_text(), trees,
                services=False, with_skill=with_skill, about={"variant": variant, "request": request})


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


def _run(case_dir: Path, run_id: str, max_usd: float, model: str, prompt: str, material: list[Path],
         services: bool = True, with_skill: bool = False, about: dict | None = None) -> RunInfo:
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
    if with_skill:
        command += ["--plugin-dir", "/home/agent/plugin"]
    # The box can see the path of its mount, so it works in a folder that says nothing.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as scratch:
        workspace, home = Path(scratch, "work"), Path(scratch, "home")
        workspace.mkdir()
        for path in material:
            if path.is_dir():
                shutil.copytree(path, workspace, dirs_exist_ok=True)
            else:
                shutil.copy(path, workspace)
        if any(path.is_dir() for path in material):
            _commit(workspace)
        home.mkdir()
        if with_skill:
            for part in (".claude-plugin", "skills"):
                shutil.copytree(PLUGIN / part, home / "plugin" / part)
        with Stack(case_dir, admin=False, seed=SEED, services=services) as stack:
            folder.mkdir(parents=True)
            trace = folder / "trace.jsonl"
            # Charged in full before starting, so a crash of the bench cannot hide a paid run.
            save_spend(spend | {charge: max_usd})
            started = time.monotonic()
            try:
                result = stack.exec(workspace, command, TIMEOUT_S, {}, env_file=TOKEN_FILE,
                                    logs=(trace, folder / "stderr.txt"), home=home)
            finally:
                _keep(workspace, folder)
                _redact(folder, token)
            minutes = round((time.monotonic() - started) / 60, 1)

    final = _final_event(result.stdout)
    cost = final["total_cost_usd"] if final else max_usd
    save_spend(spend | {charge: cost})
    info = RunInfo(cost, minutes, _outcome(result, final, LEAKS if with_skill else (*LEAKS, PLUGIN_NAME)), folder / "workspace", trace, result.memory_peak_mb)
    version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"] if with_skill else None
    record = asdict(info) | (about or {}) | {"plugin_version": version}
    (folder / "run.json").write_text(json.dumps(record, indent=2, default=str) + "\n")
    return info


def _commit(workspace: Path) -> None:
    """A repository with history, so the agent and the reader can tell what is new."""
    identity = ["-c", "user.name=Data Platform", "-c", "user.email=platform@lakeside.example", "-c", "commit.gpgsign=false"]
    for arguments in (["init", "-q", "-b", "main"], ["add", "-A"], [*identity, "commit", "-q", "-m", "Data products"]):
        subprocess.run(["git", "-C", str(workspace), *arguments], check=True)


def _final_event(stdout: str) -> dict | None:
    for line in reversed(stdout.splitlines()):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            return event
    return None


def _outcome(result: Result, final: dict | None, leaks: tuple[str, ...]) -> Outcome:
    if any(leak in result.stdout for leak in leaks):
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
    parser.add_argument("--variant", choices=["implicit", "written"], help="for the standard case")
    parser.add_argument("--request", choices=["claims", "targets"], help="for the standard case")
    parser.add_argument("--with-skill", action="store_true", help="for the standard case")
    parser.add_argument("--witness", action="store_true", help="only list what the box can see, with a cheap model")
    args = parser.parse_args()
    if args.case != "standard" and (args.variant or args.request or args.with_skill):
        parser.error("--variant, --request and --with-skill only apply to the standard case")
    if args.witness:
        info = run_witness(args.case)
    elif args.case == "standard" and args.variant and args.run_id and args.max_usd:
        info = run_standard(args.variant, args.with_skill, args.run_id, args.max_usd, args.request or "claims")
    elif args.case != "standard" and args.run_id and args.max_usd:
        info = run_agent(args.case, args.run_id, args.max_usd)
    else:
        parser.error("use --witness, or --run-id and --max-usd, and --variant for the standard case")
    print(json.dumps(asdict(info), indent=2, default=str))


if __name__ == "__main__":
    main()
