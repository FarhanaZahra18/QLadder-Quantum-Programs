"""Tests for L1-04. Run from the repo root:  pytest

The standard error of P(1) is 0.5 / sqrt(shots). A correct estimate stays within
5 standard errors of 0.5 (practically always), and must be a valid probability (0 to 1).
"""
import importlib.util
from math import sqrt
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SHOT_VALUES = [10, 100, 1000, 10_000]


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def estimates_look_right(mod, seeds=(1, 2, 3)) -> bool:
    for shots in SHOT_VALUES:
        for seed in seeds:
            p1 = mod.estimate_p1(shots, seed=seed)
            if not 0 <= p1 <= 1:
                return False
            if abs(p1 - 0.5) > 5 * 0.5 / sqrt(shots):
                return False
    return True


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = ["buggy/qiskit_buggy_hardcoded_shots.py", "buggy/pennylane_buggy_hardcoded_shots.py",
        "buggy/cirq_buggy_hardcoded_shots.py"]


@pytest.mark.parametrize("impl", IMPLS)
def test_estimates_are_close_to_half(impl):
    assert estimates_look_right(load(impl))


@pytest.mark.parametrize("impl", IMPLS)
def test_error_shrinks_with_more_shots(impl):
    mod = load(impl)
    err = lambda shots: sum(abs(mod.estimate_p1(shots, seed=s) - 0.5) for s in range(20)) / 20
    assert err(10_000) < err(100)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not estimates_look_right(load(bug))
