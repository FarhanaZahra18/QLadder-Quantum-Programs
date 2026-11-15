"""Tests for L5-04. Run from the repo root:  pytest  (counting register q0-q2, q0 = MSB; target q3)"""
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
BUGS = [f"buggy/{fw}_buggy_controlled_powers_reversed.py" for fw in ("qiskit", "pennylane", "cirq")]
EXACT = [c for c in common.CASES if abs(c[3] * 8 - round(c[3] * 8)) < 1e-12]


def test_cases_are_true_eigenpairs():
    kets = {"1": np.array([0, 1]), "-": np.array([1, -1]) / np.sqrt(2)}
    for _, U, psi, phi in common.CASES:
        assert np.allclose(U @ kets[psi], np.exp(2j * np.pi * phi) * kets[psi])


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("case", EXACT, ids=lambda c: c[0])
def test_exact_phases_read_with_certainty(impl, case):
    _, U, psi, phi = case
    p = load(impl).estimate_probs(U, psi)
    assert abs(p[round(phi * 8)] - 1) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
def test_inexact_phase_gives_nearest(impl):
    _, U, psi, phi = common.CASES[-1]                          # phi = 1/3
    p = load(impl).estimate_probs(U, psi)
    assert int(np.argmax(p)) == 3 and p[3] > 0.6               # 3/8 = 0.375 is the closest


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("m", range(8))
def test_all_eighths_with_phase_gate(impl, m):
    p = load(impl).estimate_probs(common.p_gate(2 * np.pi * m / 8), "1")
    assert abs(p[m] - 1) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
def test_non_eigenstate_gives_mixture(impl):
    p = load(impl).estimate_probs(common.T, "+")              # |+> = (|0> + |1>)/sqrt 2
    assert np.allclose(p[:2], 0.5) and np.allclose(p[2:], 0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("m", [3, 5])
def test_buggy_passes_argmax_test_for_3_and_5_eighths(bug, m):
    mod = load(bug)
    p = mod.estimate_probs(common.p_gate(2 * np.pi * m / 8), "1")
    assert int(np.argmax(p)) == m                              # weak oracle: "most likely = right"
    assert abs(p[m] - 0.73) < 0.01                             # ... but not certain


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_for_phase_zero(bug):
    assert abs(load(bug).estimate_probs(np.eye(2), "1")[0] - 1) < 1e-9


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("m", range(1, 8))
def test_buggy_caught_by_exact_probability(bug, m):
    p = load(bug).estimate_probs(common.p_gate(2 * np.pi * m / 8), "1")
    assert p[m] < 0.9                                          # correct code gives exactly 1


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_estimating_phase_of_t(bug):
    assert load(bug).estimate(common.T, "1") == 0.5            # should be 0.125 (no tie here)
