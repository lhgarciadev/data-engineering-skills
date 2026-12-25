"""Life cycle of the bench containers: PostgreSQL, the simulated source and the box.

Every container and network carries the label dataforge-bench=1, and cleanup
touches nothing else.
"""

import signal
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from bench.limits import LIMITS, MAX_SWAP_MB, PIDS, available, wait_for_room

LABEL = "dataforge-bench"
TOOLBOX_IMAGE = "bench-toolbox:1"
TOOLBOX_DIR = Path(__file__).parent.parent / "toolbox"
DATABASE = "warehouse"
POLL_S = 0.2


class AlreadyRunning(RuntimeError):
    pass


class DockerError(RuntimeError):
    pass


@dataclass(frozen=True)
class Result:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool
    out_of_memory: bool
    memory_peak_mb: int = 0


def docker(*args: str, check: bool = True) -> str:
    # A session of its own, so Ctrl-C reaches Python and not the docker client.
    p = subprocess.run(["docker", *args], capture_output=True, text=True, start_new_session=True)
    if check and p.returncode != 0:
        raise DockerError(f"docker {args[0]}: {p.stderr.strip()}")
    return p.stdout.strip()


def labelled_containers(role: str | None = None) -> list[str]:
    label = f"{LABEL}-role={role}" if role else f"{LABEL}=1"
    return docker("ps", "-aq", "--no-trunc", "--filter", f"label={label}").split()


def clean() -> None:
    """Remove everything the bench labelled, and nothing else."""
    for _ in range(5):
        # Repeated because the daemon may still be finishing a creation that was interrupted.
        if ids := labelled_containers():
            docker("rm", "-fv", *ids, check=False)
        if networks := docker("network", "ls", "-q", "--filter", f"label={LABEL}=1").split():
            docker("network", "rm", *networks, check=False)
        time.sleep(0.2)
        if not labelled_containers() and not docker("network", "ls", "-q", "--filter", f"label={LABEL}=1"):
            return
    raise DockerError("bench containers or networks are still there after cleaning")


def _cgroup(container: str, file: str) -> str | None:
    """A cgroup file of a container, or None when it is not running."""
    for path in (f"docker/{container}", f"system.slice/docker-{container}.scope"):
        try:
            return Path("/sys/fs/cgroup", path, file).read_text()
        except OSError:
            continue
    return None


def swap_mb(container: str) -> int | None:
    text = _cgroup(container, "memory.swap.current")
    return None if text is None else int(text) >> 20


def memory_mb(container: str) -> int:
    """Memory in use, without the file cache the kernel can drop."""
    current, stat = _cgroup(container, "memory.current"), _cgroup(container, "memory.stat")
    if current is None or stat is None:
        return 0
    return (int(current) - int(dict(line.split() for line in stat.splitlines())["inactive_file"])) >> 20


def _stop(number: int, frame) -> None:
    raise SystemExit(128 + number)


class Stack:
    def __init__(self, case_dir: Path, admin: bool, seed: int, services: bool = True):
        self.case_dir = case_dir.resolve()
        self.admin = admin
        self.seed = seed
        self.services = services
        self._network = f"net-{uuid.uuid4().hex[:8]}"
        self._postgres = self._source = ""

    # As the box sees them.
    database_url = f"postgresql://etl:etl@warehouse:5432/{DATABASE}"
    source_url = "http://billing:8080"

    @property
    def host_database_url(self) -> str:
        return f"postgresql://etl:etl@{self._port(self._postgres, 5432)}/{DATABASE}"

    @property
    def host_source_url(self) -> str:
        return f"http://{self._port(self._source, 8080)}"

    def __enter__(self) -> "Stack":
        wait_for_room(available)
        if labelled_containers():
            raise AlreadyRunning("bench containers exist; stop the other run or use: python -m bench.stack clean")
        # A kill or a closed terminal ends like Ctrl-C does: with an exception that cleans up.
        self._handlers = {s: signal.signal(s, _stop) for s in (signal.SIGTERM, signal.SIGHUP)}
        self._handlers[signal.SIGINT] = signal.getsignal(signal.SIGINT)
        try:
            docker("build", "-q", "-t", TOOLBOX_IMAGE, "--label", f"{LABEL}-image=1", str(TOOLBOX_DIR))
            docker("network", "create", "--label", f"{LABEL}=1", self._network)
            if self.services:
                self._start_services()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *exc) -> None:
        for number in self._handlers:
            signal.signal(number, signal.SIG_IGN)  # a second Ctrl-C must not stop the cleaning
        try:
            clean()
        finally:
            for number, handler in self._handlers.items():
                signal.signal(number, handler)

    def reset(self) -> None:
        """Empty database, and a source back at its first day with the same seed."""
        self._psql(f"DROP DATABASE {DATABASE} WITH (FORCE)")
        self._psql(f"CREATE DATABASE {DATABASE}")
        docker("restart", "-t", "0", self._source)
        self._wait_for_source()

    def exec(self, workspace: Path, command: list[str], timeout_s: int, env: dict[str, str],
             home: Path | None = None, env_file: Path | None = None,
             logs: tuple[Path, Path] | None = None) -> Result:
        """Run a command in a new box with the workspace mounted at /work.

        With home, what the command writes in its home directory stays in that folder.
        Secrets go in env_file, never in env, which other processes can read. With logs,
        both streams are written there as they arrive, so an interruption keeps them.
        """
        if self.services:
            env = {"DATABASE_URL": self.database_url, "SOURCE_URL": self.source_url, **env}
        box = docker(
            "create", *self._common("toolbox"), "--init",
            "-v", f"{workspace.resolve()}:/work",
            *(("-v", f"{home.resolve()}:/home/agent") if home else ()),
            *(arg for key, value in env.items() for arg in ("-e", f"{key}={value}")),
            *(("--env-file", str(env_file)) if env_file else ()),
            # The loop below enforces the limit; this one holds if this process is killed outright.
            TOOLBOX_IMAGE, "timeout", "--signal=KILL", str(timeout_s + 30), *command,
        )
        timed_out = swapping = False
        peak = 0
        try:
            with (
                logs[0].open("w+b") if logs else tempfile.TemporaryFile() as out,
                logs[1].open("w+b") if logs else tempfile.TemporaryFile() as err,
            ):
                p = subprocess.Popen(
                    ["docker", "start", "-a", box],
                    stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True,
                )
                deadline = time.monotonic() + timeout_s
                while p.poll() is None:
                    timed_out = time.monotonic() > deadline
                    peak = max(peak, memory_mb(box))
                    swapping = sum(swap_mb(c) or 0 for c in (box, self._postgres, self._source) if c) > MAX_SWAP_MB
                    if timed_out or swapping:
                        docker("kill", box, check=False)
                        p.wait()
                        break
                    time.sleep(POLL_S)
                exit_code, killed = docker("inspect", "-f", "{{.State.ExitCode}} {{.State.OOMKilled}}", box).split()
                out.seek(0)
                err.seek(0)
                stdout, stderr = (stream.read().decode(errors="replace") for stream in (out, err))
                return Result(int(exit_code), stdout, stderr, timed_out, swapping or killed == "true", peak)
        finally:
            docker("rm", "-fv", box, check=False)

    def _common(self, role: str) -> list[str]:
        limit = LIMITS[role]
        memory = f"{limit.memory_mb}m"
        return [
            "--label", f"{LABEL}=1", "--label", f"{LABEL}-role={role}", "--network", self._network,
            "--cpus", str(limit.cpus), "--memory", memory, "--memory-swap", memory,
            "--pids-limit", str(PIDS), "--log-opt", "max-size=10m",
        ]

    def _start_services(self) -> None:
        self._postgres = docker(
            "run", "-d", *self._common("postgres"), "--network-alias", "warehouse", "-p", "127.0.0.1::5432",
            "-e", "POSTGRES_USER=etl", "-e", "POSTGRES_PASSWORD=etl", "-e", f"POSTGRES_DB={DATABASE}",
            "postgres:17-alpine",
        )
        if swap_mb(self._postgres) is None:
            raise DockerError("cannot read the swap of a container, so the memory limit cannot be enforced")
        self._source = docker(
            "run", "-d", *self._common("source"), "--network-alias", "billing", "-p", "127.0.0.1::8080",
            "-e", "PORT=8080", "-e", f"SEED={self.seed}", "-e", f"ADMIN={int(self.admin)}",
            "-v", f"{self.case_dir / 'source'}:/srv:ro", "python:3.12-slim", "python", "-u", "/srv/server.py",
        )
        # Over TCP on purpose: the image's first, temporary server listens only on the socket.
        self._wait("postgres", self._postgres, "pg_isready", "-h", "127.0.0.1", "-U", "etl")
        self._wait_for_source()

    def _wait_for_source(self) -> None:
        probe = "import socket; socket.create_connection(('127.0.0.1', 8080), 1)"
        self._wait("source", self._source, "python", "-c", probe)

    def _wait(self, name: str, container: str, *probe: str) -> None:
        for _ in range(120):
            try:
                docker("exec", container, *probe)
                return
            except DockerError:
                time.sleep(0.25)
        raise DockerError(f"{name} did not start: {docker('logs', '--tail', '20', container, check=False)}")

    def _psql(self, statement: str) -> None:
        docker("exec", self._postgres, "psql", "-U", "etl", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-qc", statement)

    def _port(self, container: str, port: int) -> str:
        return docker("port", container, str(port)).splitlines()[0]


if __name__ == "__main__":
    if sys.argv[1:] != ["clean"]:
        sys.exit("usage: python -m bench.stack clean")
    clean()
