"""Hard limits of the bench, and the check that refuses to start without room."""

import shutil
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

MIN_MEM_AVAILABLE_MB = 6 * 1024
MIN_DISK_FREE_MB = 20 * 1024
MAX_SWAP_MB = 256
PIDS = 512


@dataclass(frozen=True)
class Limit:
    cpus: float
    memory_mb: int


LIMITS = {
    "toolbox": Limit(cpus=2.5, memory_mb=2560),
    "postgres": Limit(cpus=1.0, memory_mb=1024),
    "source": Limit(cpus=0.5, memory_mb=512),
}


class NotEnoughResources(RuntimeError):
    pass


def preflight(mem_available_mb: int, disk_free_mb: int) -> None:
    if mem_available_mb < MIN_MEM_AVAILABLE_MB:
        raise NotEnoughResources(f"{mem_available_mb} MB of memory available, {MIN_MEM_AVAILABLE_MB} needed")
    if disk_free_mb < MIN_DISK_FREE_MB:
        raise NotEnoughResources(f"{disk_free_mb} MB of disk free, {MIN_DISK_FREE_MB} needed")


def wait_for_room(read: Callable[[], tuple[int, int]], timeout_s: float = 60, pause_s: float = 2) -> None:
    """Preflight that tolerates the seconds a finished run takes to give memory back."""
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            return preflight(*read())
        except NotEnoughResources:
            if time.monotonic() > deadline:
                raise
            time.sleep(pause_s)


def available() -> tuple[int, int]:
    """Memory available and disk free on this machine, in MB."""
    fields = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    return int(fields["MemAvailable"].split()[0]) // 1024, shutil.disk_usage("/").free >> 20
