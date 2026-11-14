"""Tests for L1-03. Run from the repo root:  pytest

Results are random now, so we can't expect exactly 500/500.
With 1000 shots and p = 0.5, the count of "1" varies by about +/-16 (one standard deviation).
We accept 400-600, which is over 6 standard deviations wide: a correct program
practically never fails, but a real bug (like 85/15) is always caught.
"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SHOTS = 1000
LOW, HIGH = 400, 600


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def is_equal_superposition(counts: dict[str, int]) -> bool:
    return (set(counts) <= {"0", "1"}
            and sum(counts.values()) == SHOTS
            and LOW <= counts.get("1", 0) <= HIGH)


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = ["buggy/qiskit_buggy_wrong_angle.py", "buggy/pennylane_buggy_wrong_angle.py",
        "buggy/cirq_buggy_wrong_angle.py"]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("seed", [1, 2, 3, None])  # None = truly random run
def test_correct_version_is_roughly_50_50(impl, seed):
    assert is_equal_superposition(load(impl).run(shots=SHOTS, seed=seed))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not is_equal_superposition(load(bug).run(shots=SHOTS))
