import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from bench.stack import AlreadyRunning, Stack, labelled_containers

BENCH = Path(__file__).parent.parent
CASE = Path(__file__).parent / "stub_case"

ALLOCATE_4_GB = """
import time
held = []
for _ in range(64):
    held.append(bytearray(b"x") * (64 << 20))
time.sleep(60)
"""


@pytest.fixture
def stack():
    with Stack(CASE, admin=True, seed=1) as s:
        yield s


def test_container_has_hard_limits(stack, tmp_path):
    r = stack.exec(tmp_path, ["cat", "/sys/fs/cgroup/memory.max"], 30, {})
    assert r.stdout.split() == [str(2560 * 1024 * 1024)]


def test_swapping_container_is_killed(stack, tmp_path):
    r = stack.exec(tmp_path, ["python", "-c", ALLOCATE_4_GB], 60, {})
    assert r.out_of_memory
    assert not r.timed_out
    assert 2000 < r.memory_peak_mb <= 2560
    assert labelled_containers("toolbox") == []


def test_timeout_kills_the_container(stack, tmp_path):
    assert stack.exec(tmp_path, ["sleep", "60"], 2, {}).timed_out
    assert labelled_containers("toolbox") == []


def test_exit_code_and_streams_are_returned(stack, tmp_path):
    r = stack.exec(tmp_path, ["bash", "-c", "echo out; echo $EXTRA >&2; touch made; exit 3"], 30, {"EXTRA": "err"})
    assert (r.exit_code, r.stdout, r.stderr) == (3, "out\n", "err\n")
    assert not r.timed_out and not r.out_of_memory
    assert (tmp_path / "made").exists()


def test_output_that_is_not_utf8_is_kept(stack, tmp_path):
    out, err = tmp_path / "out.txt", tmp_path / "err.txt"
    r = stack.exec(tmp_path, ["printf", r"a\xffb"], 30, {}, logs=(out, err))
    assert r.stdout == "a\ufffdb"
    assert out.read_bytes() == b"a\xffb"


def test_box_has_its_own_time_limit(stack, tmp_path):
    """If this process is killed outright, the command still ends."""
    r = stack.exec(tmp_path, ["bash", "-c", "tr '\\0' ' ' < /proc/$PPID/cmdline"], 30, {})
    assert r.stdout.startswith("timeout --signal=KILL 60 ")


def test_reset_leaves_an_empty_database(stack, tmp_path):
    def sql(query):
        return stack.exec(tmp_path, ["bash", "-c", f'psql "$DATABASE_URL" -Atc "{query}"'], 30, {})

    assert sql("CREATE TABLE t (x int)").exit_code == 0
    stack.reset()
    assert sql("SELECT to_regclass('t') IS NULL").stdout == "t\n"


def test_box_reaches_the_source_before_and_after_reset(stack, tmp_path):
    call = ["bash", "-c", 'curl -fsS "$SOURCE_URL/"']
    assert stack.exec(tmp_path, call, 30, {}).stdout == "ok"
    stack.reset()
    assert stack.exec(tmp_path, call, 30, {}).stdout == "ok"


def test_refuses_a_second_stack(stack):
    with pytest.raises(AlreadyRunning):
        Stack(CASE, admin=True, seed=1).__enter__()
    assert len(labelled_containers()) == 2  # the first one is untouched


def test_interrupt_leaves_nothing_running():
    with pytest.raises(KeyboardInterrupt):
        with Stack(CASE, admin=True, seed=1):
            raise KeyboardInterrupt
    assert labelled_containers() == []


@pytest.mark.parametrize("sent", [signal.SIGINT, signal.SIGTERM, signal.SIGHUP])
@pytest.mark.parametrize("role", ["postgres", "toolbox"])
def test_interruption_by_signal_leaves_nothing_running(tmp_path, role, sent):
    """Ctrl-C, a kill or a closed terminal, while services start and while a command runs."""
    script = (
        "from pathlib import Path; from bench.stack import Stack\n"
        f"with Stack(Path({str(CASE)!r}), admin=True, seed=1) as s:\n"
        f"    s.exec(Path({str(tmp_path)!r}), ['sleep', '60'], 90, {{}})\n"
    )
    p = subprocess.Popen([sys.executable, "-c", script], cwd=BENCH, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 60
    while not labelled_containers(role) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert labelled_containers(role)
    p.send_signal(sent)
    assert p.wait(timeout=60) != 0
    assert labelled_containers() == []


def test_without_services_the_box_is_alone(tmp_path):
    with Stack(CASE, admin=False, seed=1, services=False) as stack:
        assert labelled_containers() == []
        r = stack.exec(tmp_path, ["bash", "-c", "echo ${DATABASE_URL:-none} ${SOURCE_URL:-none}"], 30, {})
    assert r.stdout == "none none\n"
