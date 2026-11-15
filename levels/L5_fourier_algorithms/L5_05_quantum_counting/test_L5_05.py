"""Tests for L5-05. Run from the repo root:  pytest  (N = 8, counting register q0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_counting_register_too_small.py" for fw in ("qiskit", "pennylane", "cirq")]
SETS = common.MARKED_SETS


def test_grover_matrix_is_unitary_with_expected_eigenphases():
    for M, marked in SETS.items():
        G = common.grover_matrix(marked)
        assert np.allclose(G.conj().T @ G, np.eye(8))
        if 0 < M < 8:
            theta = np.arcsin(np.sqrt(M / 8))
            phases = np.angle(np.linalg.eigvals(G))
            assert np.any(np.isclose(phases, 2 * theta)) and np.any(np.isclose(phases, -2 * theta))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("M", list(SETS))
def test_counts_every_m(impl, M):
    assert load(impl).count_marked(SETS[M]) == M


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("M", [1, 2, 3])
def test_distribution_symmetric_and_identical_across_frameworks(impl, M):
    p = load(impl).outcome_probs(SETS[M])
    assert np.allclose(p[1:], p[1:][::-1], atol=1e-9)                 # p[m] = p[32 - m]
    ref = load("qiskit_impl.py").outcome_probs(SETS[M])
    assert np.allclose(p, ref, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_no_marked_and_all_marked_are_exact(impl):
    mod = load(impl)
    assert abs(mod.outcome_probs(SETS[0])[0] - 1) < 1e-9               # phi = 0
    assert abs(mod.outcome_probs(SETS[8])[16] - 1) < 1e-9              # phi = 1/2


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("M", [0, 1, 4, 7, 8])
def test_buggy_hidden_for_usual_cases(bug, M):
    assert load(bug).count_marked(SETS[M]) == M


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_for_m_2_3_5_6(bug):
    mod = load(bug)
    assert [mod.count_marked(SETS[M]) for M in (2, 3, 5, 6)] == [1, 4, 4, 7]
