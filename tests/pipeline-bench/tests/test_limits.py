import pytest

from bench.limits import LIMITS, NotEnoughResources, preflight, wait_for_room


def test_limits_fit_budget():
    assert sum(l.cpus for l in LIMITS.values()) <= 4
    assert sum(l.memory_mb for l in LIMITS.values()) <= 4096


@pytest.mark.parametrize("mem,disk", [(6_143, 50_000), (30_000, 20_479)])
def test_preflight_refuses(mem, disk):
    with pytest.raises(NotEnoughResources):
        preflight(mem, disk)


def test_preflight_accepts_the_minimum():
    preflight(6_144, 20_480)


def test_waits_for_memory_a_previous_run_is_releasing():
    readings = iter([(6_000, 50_000), (6_100, 50_000), (6_500, 50_000)])
    wait_for_room(lambda: next(readings), timeout_s=5, pause_s=0)
    assert list(readings) == []


def test_gives_up_when_memory_never_comes_back():
    with pytest.raises(NotEnoughResources):
        wait_for_room(lambda: (6_000, 50_000), timeout_s=0.05, pause_s=0.01)
