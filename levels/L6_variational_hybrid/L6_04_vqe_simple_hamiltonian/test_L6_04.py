"""Tests for L6-04. Run from the repo root:  pytest  (q0-first states)"""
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
BUGS = [f"buggy/{fw}_buggy_ansatz_not_entangling.py" for fw in ("qiskit", "pennylane", "cirq")]
HAMS = {"heisenberg": common.HEISENBERG, "product": common.PRODUCT}


@lru_cache(maxsize=None)
def result(path: str, ham: str):
    t, h = load(path).run_vqe(HAMS[ham])
    return tuple(t), tuple(h)


def test_classical_reference():
    assert common.ground_energy(common.HEISENBERG) == pytest.approx(-3.0)
    singlet = np.array([0, 1, -1, 0]) / np.sqrt(2)
    assert abs(np.vdot(common.ground_state(common.HEISENBERG), singlet)) ** 2 == pytest.approx(1.0)
    assert common.ground_energy(common.PRODUCT) == pytest.approx(-1 - np.sqrt(1.25))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("ham", HAMS)
def test_vqe_reaches_exact_ground_energy(impl, ham):
    t, h = result(impl, ham)
    assert h[-1] == pytest.approx(common.ground_energy(HAMS[ham]), abs=1e-6)
    fid = abs(np.vdot(common.ground_state(HAMS[ham]), load(impl).state(np.array(t)))) ** 2
    assert fid == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_energy_never_below_ground(impl):
    assert min(result(impl, "heisenberg")[1]) >= common.ground_energy(common.HEISENBERG) - 1e-9


@pytest.mark.parametrize("ham", HAMS)
def test_frameworks_follow_the_same_path(ham):
    hs = [np.array(result(i, ham)[1]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_looks_healthy(bug):
    _, h = result(bug, "heisenberg")
    assert h[-1] < h[0]                                                   # energy went down
    assert abs(h[-1] - h[-2]) < 1e-9                                      # optimiser converged
    assert h[-1] >= common.ground_energy(common.HEISENBERG) - 1e-9        # variational bound holds
    assert result(bug, "product")[1][-1] == pytest.approx(common.ground_energy(common.PRODUCT), abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_exact_ground_energy(bug):
    t, h = result(bug, "heisenberg")
    assert h[-1] == pytest.approx(-1.0, abs=1e-6)                        # best product state, not -3
    assert abs(np.vdot(common.ground_state(common.HEISENBERG), load(bug).state(np.array(t)))) ** 2 < 0.6
