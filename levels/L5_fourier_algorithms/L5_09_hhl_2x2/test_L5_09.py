"""Tests for L5-09. Run from the repo root:  pytest  (qubits q0-first: ancilla, clock, clock, x)"""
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
BUGS = [f"buggy/{fw}_buggy_eigenvalue_not_inverted.py" for fw in ("qiskit", "pennylane", "cirq")]
EASY = [0.0, np.pi, np.pi / 2]                 # |0>, |1>, |+> (an eigenvector of A)
GENERAL = [np.pi / 3, 2 * np.pi / 3, -np.pi / 4, 1.0]


def test_classical_reference():
    assert np.allclose(np.linalg.eigvalsh(common.A), common.EIGENVALUES)
    assert np.isclose(np.linalg.cond(common.A), common.KAPPA)
    assert np.allclose(common.classical_solution(0.0), np.array([3, -1]) / np.sqrt(10))
    assert np.isclose(common.classical_success(0.0), 0.625)
    for lam in common.EIGENVALUES:                           # the clock reads lambda exactly
        assert np.isclose(lam * common.T_EVOL / (2 * np.pi) * 2 ** common.N_CLOCK, lam)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("theta", common.THETAS)
def test_hhl_solves_the_system(impl, theta):
    p1, x, leftover = load(impl).solve(theta)
    assert common.fidelity(x, theta) == pytest.approx(1.0, abs=1e-9)
    assert p1 == pytest.approx(common.classical_success(theta), abs=1e-9)
    assert leftover == pytest.approx(0.0, abs=1e-12)          # clock fully uncomputed


@pytest.mark.parametrize("impl", IMPLS)
def test_phase_estimation_reads_eigenvalues(impl):
    mod = load(impl)
    assert np.allclose(mod.eigen_probs(0.0), [0, 0.5, 0.5, 0], atol=1e-9)        # b = |0>: half on each eigenvalue
    assert np.allclose(mod.eigen_probs(np.pi / 2), [0, 0, 1, 0], atol=1e-9)      # |+> has lambda = 2
    assert np.allclose(mod.eigen_probs(-np.pi / 2), [0, 1, 0, 0], atol=1e-9)     # |-> has lambda = 1


@pytest.mark.parametrize("theta", common.THETAS)
def test_frameworks_agree(theta):
    states = [load(i).state(theta) for i in IMPLS]
    for s in states[1:]:
        assert abs(np.vdot(states[0], s)) ** 2 == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("theta", EASY)
def test_buggy_passes_probability_check_on_easy_inputs(bug, theta):
    probs = load(bug).solution_probs(theta)
    assert np.allclose(probs, common.classical_solution(theta) ** 2, atol=1e-9)    # looks right


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_amplitudes_and_success_probability(bug):
    mod = load(bug)
    p1, x, _ = mod.solve(0.0)
    assert common.fidelity(x, 0.0) == pytest.approx(0.64, abs=1e-9)    # it returned A b, not A^-1 b
    assert p1 != pytest.approx(common.classical_success(0.0), abs=1e-3)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("theta", GENERAL)
def test_buggy_caught_by_probabilities_on_general_b(bug, theta):
    probs = load(bug).solution_probs(theta)
    assert not np.allclose(probs, common.classical_solution(theta) ** 2, atol=1e-3)
