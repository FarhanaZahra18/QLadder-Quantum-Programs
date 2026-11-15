"""Tests for L6-08. Run from the repo root:  pytest  (q0-first states)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_overlap_penalty.py" for fw in ("qiskit", "pennylane", "cirq")]
EXACT = common.eigenvalues()


@lru_cache(maxsize=None)
def vqd(path: str):
    e, s = load(path).run_vqd()
    return tuple(e), tuple(map(tuple, s))


def test_classical_spectrum():
    assert np.allclose(EXACT, [-1.53291, -0.38753, 0.38753, 1.53291], atol=1e-5)
    assert np.min(np.diff(EXACT)) > 0.5                                   # no degeneracy


@pytest.mark.parametrize("impl", IMPLS)
def test_energy_matches_matrix(impl):
    mod, t = load(impl), common.STARTS[1]
    s = mod.state(t)
    assert mod.energy(t) == pytest.approx(float(np.real(np.vdot(s, common.matrix() @ s))), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_vqd_finds_three_lowest_levels(impl):
    energies, states = vqd(impl)
    assert np.allclose(energies, EXACT[:3], atol=1e-4)
    vecs = common.eigenvectors()
    for k, s in enumerate(states):
        assert abs(np.vdot(vecs[:, k], np.array(s))) ** 2 == pytest.approx(1.0, abs=1e-4)


@pytest.mark.parametrize("impl", IMPLS)
def test_levels_are_orthogonal(impl):
    _, states = vqd(impl)
    for i in range(3):
        for j in range(i):
            assert abs(np.vdot(np.array(states[j]), np.array(states[i]))) ** 2 < 1e-6


def test_frameworks_agree():
    es = [np.array(vqd(i)[0]) for i in IMPLS]
    assert np.allclose(es[0], es[1], atol=1e-9) and np.allclose(es[0], es[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_results_still_look_physical(bug):
    energies, _ = vqd(bug)
    for e in energies:
        assert e >= EXACT[0] - 1e-9                                       # variational bound
        assert np.min(np.abs(EXACT - e)) < 1e-4                           # it IS an eigenvalue of H


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    energies, states = vqd(bug)
    assert energies[1] == pytest.approx(EXACT[0], abs=1e-4)               # level 1 fell back to the ground state
    assert abs(np.vdot(np.array(states[0]), np.array(states[1]))) ** 2 > 0.99
