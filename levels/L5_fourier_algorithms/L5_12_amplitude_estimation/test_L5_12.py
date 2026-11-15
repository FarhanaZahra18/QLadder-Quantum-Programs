"""Tests for L5-12. Run from the repo root:  pytest  (counting register q0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_oracle_marks_wrong_state.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_classical_pieces():
    th = 0.8
    A = np.array([[np.cos(th / 2), -np.sin(th / 2)], [np.sin(th / 2), np.cos(th / 2)]])
    Z = np.diag([1, -1])
    Qm = A @ Z @ A.T @ Z
    assert np.allclose(Qm, np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]))   # Q = RY(2 theta_A)
    for k, a in enumerate(common.EXACT_A, start=1):
        assert common.estimate(k) == pytest.approx(a) and common.estimate(common.M - k) == pytest.approx(a)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", common.EXACT_A)
def test_exact_amplitudes_are_found_with_certainty(impl, a):
    d = load(impl).estimate_distribution(a)
    assert d[round(a, 6)] == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", common.TEST_A)
def test_error_bound_holds_with_probability_8_over_pi2(impl, a):
    assert load(impl).p_within_bound(a) >= 8 / np.pi ** 2


@pytest.mark.parametrize("impl", IMPLS)
def test_known_distribution_for_a_03(impl):
    d = load(impl).estimate_distribution(0.3)
    assert d[round(common.EXACT_A[0], 6)] == pytest.approx(0.473, abs=1e-3)
    assert d[0.5] == pytest.approx(0.388, abs=1e-3)


@pytest.mark.parametrize("a", common.TEST_A)
def test_frameworks_agree(a):
    p = [load(i).m_probs(a) for i in IMPLS]
    assert np.allclose(p[0], p[1], atol=1e-9) and np.allclose(p[0], p[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_at_a_half(bug):
    assert load(bug).estimate_distribution(0.5) == pytest.approx({0.5: 1.0}, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("a", common.TEST_A)
def test_buggy_still_a_valid_distribution(bug, a):
    d = load(bug).estimate_distribution(a)
    assert sum(d.values()) == pytest.approx(1.0) and all(0 <= e <= 1 for e in d)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("a", [x for x in common.TEST_A if abs(x - 0.5) > 1e-9])
def test_buggy_caught_estimates_one_minus_a(bug, a):
    mod = load(bug)
    assert mod.p_within_bound(a) < 8 / np.pi ** 2
    good = load("qiskit_impl.py").estimate_distribution(1 - a)
    assert mod.estimate_distribution(a) == pytest.approx(good, abs=1e-9)
