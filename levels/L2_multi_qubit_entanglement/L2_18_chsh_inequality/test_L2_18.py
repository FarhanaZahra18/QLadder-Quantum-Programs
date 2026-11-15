"""Tests for L2-18. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_angle_set.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_no_classical_strategy_beats_2():
    assert common.best_classical_s() == 2


@pytest.mark.parametrize("impl", IMPLS)
def test_correlation_is_cos_of_angle_difference(impl):
    mod = load(impl)
    for a, b in [(0, 0), (0, np.pi / 3), (1.0, 0.2), (np.pi / 2, 3 * np.pi / 4)]:
        assert abs(mod.correlation(a, b) - np.cos(a - b)) < 1e-6


@pytest.mark.parametrize("impl", IMPLS)
def test_quantum_reaches_tsirelson_bound(impl):
    mod = load(impl)
    assert abs(mod.S() - 2 * np.sqrt(2)) < 1e-6
    assert 2.65 <= mod.S(sampled=True) <= 3.0  # sampled: noisy but clearly above 2


@pytest.mark.parametrize("impl", IMPLS)
def test_angle_family_matches_formula(impl):
    mod = load(impl)
    for t in np.linspace(0, np.pi, 9):
        assert abs(mod.S(common.angles_for(t)) - (3 * np.cos(t) - np.cos(3 * t))) < 1e-6


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert abs(load(bug).S()) < 2  # no violation: the bad angles hide the entanglement
