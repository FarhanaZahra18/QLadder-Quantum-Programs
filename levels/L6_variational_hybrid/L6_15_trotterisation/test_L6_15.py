"""Tests for L6-15. Run from the repo root:  pytest  (q0-first states)"""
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
BUGS = [f"buggy/{fw}_buggy_step_not_divided.py" for fw in ("qiskit", "pennylane", "cirq")]
EXACT = common.exact_state()


def test_exact_reference():
    H = common.hamiltonian()
    assert np.allclose(H, H.T)
    psi = common.exact_state(t=0.0)
    assert common.fidelity(psi, np.eye(8)[0]) == pytest.approx(1.0)
    assert np.linalg.norm(EXACT) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_single_step_matches_product_formula(impl):
    """One step = exp(-i H_ZZ T) then exp(-i H_X T) exactly, computed with matrices."""
    zz = -common.J * (common._op("ZZI") + common._op("IZZ"))
    x = -common.H_FIELD * (common._op("XII") + common._op("IXI") + common._op("IIX"))

    def expm(m, t):
        w, v = np.linalg.eigh(m)
        return v @ np.diag(np.exp(-1j * w * t)) @ v.conj().T

    ref = expm(x, common.T) @ expm(zz, common.T) @ np.eye(8)[0]
    assert common.fidelity(load(impl).state(1), ref) == pytest.approx(1.0, abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_converges_to_exact_like_one_over_n_squared(impl):
    mod = load(impl)
    infid = [1 - common.fidelity(mod.state(n), EXACT) for n in common.STEPS]
    assert all(b < a for a, b in zip(infid, infid[1:]))
    assert infid[-1] < 1e-3
    ratio = infid[-2] / infid[-1]                                   # doubling n: about 4x smaller
    assert 3.5 < ratio < 4.5
    assert common.z0(mod.state(32)) == pytest.approx(common.z0(EXACT), abs=5e-4)


@pytest.mark.parametrize("n", common.STEPS)
def test_frameworks_agree(n):
    states = [load(i).state(n) for i in IMPLS]
    assert common.fidelity(states[0], states[1]) == pytest.approx(1.0, abs=1e-10)
    assert common.fidelity(states[0], states[2]) == pytest.approx(1.0, abs=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_n1_and_no_field(bug):
    mod = load(bug)
    assert common.fidelity(mod.state(1), load("qiskit_impl.py").state(1)) == pytest.approx(1.0, abs=1e-10)
    for n in common.STEPS:                                          # h = 0: |000> is an eigenstate
        assert common.fidelity(mod.state(n, h=0.0), common.exact_state(h=0.0)) == pytest.approx(1.0, abs=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_convergence(bug):
    mod = load(bug)
    assert 1 - common.fidelity(mod.state(32), EXACT) > 0.1          # should be < 1e-3
