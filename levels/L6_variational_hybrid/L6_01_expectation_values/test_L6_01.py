"""Tests for L6-01. Run from the repo root:  pytest  (q0-first labels and bitstrings)"""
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
BUGS = [f"buggy/{fw}_buggy_y_basis_sign_flipped.py" for fw in ("qiskit", "pennylane", "cirq")]
LABELS = ["ZZ", "XI", "IY", "YX", "ZI", "IZ", "XX", "YY", "XY", "YZ"]


def test_classical_reference():
    H = common.hamiltonian()
    assert np.allclose(H, H.conj().T)
    assert common.classical_term((0.0, 0.0, 0.0), "ZZ") == pytest.approx(1.0)       # |00>
    assert common.classical_term((np.pi, 0.0, 0.0), "ZI") == pytest.approx(-1.0)    # |11>
    for prm in common.REAL_PARAMS:                                                   # real state: odd-Y terms vanish
        assert common.classical_term(prm, "IY") == pytest.approx(0.0, abs=1e-12)
        assert common.classical_term(prm, "YX") == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("prm", common.PARAMS)
def test_exact_expectation(impl, prm):
    assert load(impl).exact_expectation(prm) == pytest.approx(common.classical_expectation(prm), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("prm", common.PARAMS)
def test_measured_equals_exact(impl, prm):
    mod = load(impl)
    assert mod.measured_expectation(prm) == pytest.approx(mod.exact_expectation(prm), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("label", LABELS)
def test_every_pauli_term_by_measurement(impl, label):
    prm = common.COMPLEX_PARAMS[1]
    assert load(impl).measured_term(prm, label) == pytest.approx(common.classical_term(prm, label), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_qubit_order_of_single_terms(impl):
    mod = load(impl)
    assert mod.measured_term((np.pi, 0.0, 0.0), "ZI") == pytest.approx(-1.0)     # RY(pi) on q0, CNOT -> |11>
    assert mod.measured_term((0.0, np.pi, 0.0), "ZI") == pytest.approx(1.0)      # RX(pi) on q1 -> |01>
    assert mod.measured_term((0.0, np.pi, 0.0), "IZ") == pytest.approx(-1.0)


@pytest.mark.parametrize("prm", common.PARAMS)
def test_shots_within_noise_and_frameworks_agree(prm):
    vals = [load(i).measured_expectation(prm, common.SHOTS) for i in IMPLS]
    assert np.allclose(vals, vals[0], atol=1e-12)                               # same seeded shot data
    assert vals[0] == pytest.approx(common.classical_expectation(prm), abs=0.05)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("prm", common.REAL_PARAMS)
def test_buggy_passes_on_real_states(bug, prm):
    assert load(bug).measured_expectation(prm) == pytest.approx(common.classical_expectation(prm), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_exact_path_is_fine(bug):
    for prm in common.PARAMS:
        assert load(bug).exact_expectation(prm) == pytest.approx(common.classical_expectation(prm), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("prm", common.COMPLEX_PARAMS)
def test_buggy_caught_on_complex_states(bug, prm):
    mod = load(bug)
    assert mod.measured_expectation(prm) != pytest.approx(mod.exact_expectation(prm), abs=1e-2)
    assert mod.measured_term(prm, "IY") == pytest.approx(-common.classical_term(prm, "IY"), abs=1e-9)
