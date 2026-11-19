"""Tests for L7-03. Run from the repo root:  pytest  (times in microseconds)"""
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
BUGS = [f"buggy/{fw}_buggy_dephasing_ignores_t1.py" for fw in ("qiskit", "pennylane", "cirq")]
PLUS = np.full((2, 2), 0.5, dtype=complex)




@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("t", [0.0, 10.0, 35.0, 80.0])
def test_kraus_valid_and_coherence_decay(impl, t):
    k = load(impl).idle_kraus(t)
    assert np.allclose(sum(x.conj().T @ x for x in k), np.eye(2))
    out = common.apply_kraus(PLUS, k)
    assert out[0, 1] == pytest.approx(0.5 * np.exp(-t / common.T2))
    one = common.apply_kraus(np.diag([0, 1]).astype(complex), k)
    assert np.real(one[1, 1]) == pytest.approx(np.exp(-t / common.T1))


@pytest.mark.parametrize("impl", IMPLS)
def test_experiments_match_formulas(impl):
    mod = load(impl)
    for t in common.TIMES:
        assert mod.t1_experiment(t) == pytest.approx(common.classical_p1(t), abs=1e-10)
        assert mod.ramsey(t) == pytest.approx(common.classical_ramsey_p0(t), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_fits_recover_t1_and_t2(impl):
    f1, f2 = load(impl).measured_t1_t2()
    assert f1 == pytest.approx(common.T1, rel=1e-6) and f2 == pytest.approx(common.T2, rel=1e-6)


@pytest.mark.parametrize("impl", ["pennylane_impl.py", "cirq_impl.py"])
def test_matches_builtin_channel(impl):
    mod = load(impl)
    for t in (10.0, 20.0, 60.0):
        assert np.allclose(mod.idle(PLUS, t), mod.builtin_idle(PLUS, t), atol=1e-10)


def test_matches_qiskit_aer_thermal_relaxation():
    mod = load("qiskit_impl.py")
    from qiskit.quantum_info import DensityMatrix
    for t in (10.0, 20.0, 60.0):
        rho = DensityMatrix(PLUS)
        assert np.allclose(mod.idle(rho, t).data, mod.builtin_idle(rho, t).data, atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_unphysical_t2_rejected(impl):
    with pytest.raises(ValueError):
        load(impl).idle_kraus(10.0, t1=50.0, t2=120.0)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_t1_and_long_t1_checks(bug):
    mod = load(bug)
    f1, _ = mod.measured_t1_t2()
    assert f1 == pytest.approx(common.T1, rel=1e-6)
    assert mod.measured_t1_t2(t1=1e9)[1] == pytest.approx(common.T2, rel=1e-6)
    k = mod.idle_kraus(35.0)
    assert np.allclose(sum(x.conj().T @ x for x in k), np.eye(2))              # still a valid channel


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_t2_fit(bug):
    _, f2 = load(bug).measured_t1_t2()
    assert f2 == pytest.approx(1 / (1 / common.T2 + 1 / (2 * common.T1)), rel=1e-6)   # 23.08 us, not 30
