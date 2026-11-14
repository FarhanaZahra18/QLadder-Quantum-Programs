"""Tests for L2-01. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / np.sqrt(2)


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_bit_order.py" for fw in ("qiskit", "pennylane", "cirq")]
ALL = [(b0, b1) for b0 in (0, 1) for b1 in (0, 1)]


def common_convention_ok(mod) -> bool:
    return all(mod.counts_q0_first(b0, b1, shots=50) == {f"{b0}{b1}": 50} for b0, b1 in ALL)


@pytest.mark.parametrize("impl", IMPLS)
def test_qubit0_first_convention_agrees_across_frameworks(impl):
    assert common_convention_ok(load(impl))


def test_native_bitstrings_differ():
    # X on qubit 0 only: Qiskit writes "01", PennyLane and Cirq write "10"
    assert load("qiskit_impl.py").native_counts(1, 0, shots=50) == {"01": 50}
    assert load("pennylane_impl.py").native_counts(1, 0, shots=50) == {"10": 50}
    assert load("cirq_impl.py").native_counts(1, 0, shots=50) == {"10": 50}


def test_statevector_index_order():
    # |q0=1, q1=0>: Qiskit puts it at index 1, PennyLane and Cirq at index 2
    assert np.allclose(load("qiskit_impl.py").statevector(1, 0), [0, 1, 0, 0])
    assert np.allclose(load("pennylane_impl.py").statevector(1, 0), [0, 0, 1, 0])
    assert np.allclose(load("cirq_impl.py").statevector(1, 0), [0, 0, 1, 0])


def test_tensor_product():
    plus, zero = np.array([R, R]), np.array([1, 0])
    # H on qubit 0: big-endian = kron(q0, q1); little-endian = kron(q1, q0)
    assert np.allclose(load("qiskit_impl.py").statevector(0, 0, h0=True), np.kron(zero, plus), atol=1e-6)
    assert np.allclose(load("pennylane_impl.py").statevector(0, 0, h0=True), np.kron(plus, zero), atol=1e-6)
    assert np.allclose(load("cirq_impl.py").statevector(0, 0, h0=True), np.kron(plus, zero), atol=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    assert not common_convention_ok(load(bug))
