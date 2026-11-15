"""Tests for L5-01. Run from the repo root:  pytest  (qubit-0-first, q0 = most significant bit)"""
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
BUGS = [f"buggy/{fw}_buggy_missing_final_swaps.py" for fw in ("qiskit", "pennylane", "cirq")]
F = common.dft()


def test_dft_is_unitary():
    assert np.allclose(F.conj().T @ F, np.eye(8))


@pytest.mark.parametrize("impl", IMPLS)
def test_hand_built_equals_dft(impl):
    assert np.allclose(load(impl).qft_matrix(), F, atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_builtin_equals_dft(impl):
    assert np.allclose(load(impl).builtin_matrix(), F, atol=1e-9)


def test_qiskit_builtin_is_little_endian():
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import QFTGate
    from qiskit.quantum_info import Operator
    qc = QuantumCircuit(3)
    qc.append(QFTGate(3), [0, 1, 2])                      # NOT reversed
    assert not np.allclose(Operator(qc).reverse_qargs().data, F)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("r", [1, 2, 4, 8])
def test_periodic_input_peaks_at_multiples_of_n_over_r(impl, r):
    p = load(impl).qft_probs(common.periodic_state(r))
    peaks = [k for k in range(8) if p[k] > 1e-9]
    assert peaks == list(range(0, 8, 8 // r))
    assert np.allclose([p[k] for k in peaks], 1 / r)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("x", range(8))
def test_buggy_hidden_by_basis_input_probabilities(bug, x):
    assert np.allclose(load(bug).qft_probs(np.eye(8)[x]), 1 / 8)          # uniform either way


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_periodic_input_and_matrix(bug):
    mod = load(bug)
    p = mod.qft_probs(common.periodic_state(2))
    assert [k for k in range(8) if p[k] > 1e-9] == [0, 1]                 # should be [0, 4]
    assert not np.allclose(mod.qft_matrix(), F)
    S = np.eye(8)[[int(format(k, "03b")[::-1], 2) for k in range(8)]]     # bit-reversal permutation
    assert np.allclose(S @ mod.qft_matrix(), F)                            # it is exactly bit-reversed
