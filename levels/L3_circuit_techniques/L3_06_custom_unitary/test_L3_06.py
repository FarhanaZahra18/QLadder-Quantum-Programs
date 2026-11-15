"""Tests for L3-06. Run from the repo root:  pytest  (all matrices qubit-0-first)"""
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
BUGS = [f"buggy/{fw}_buggy_wrong_matrix_ordering.py" for fw in ("qiskit", "pennylane", "cirq")]
MATS = {"sqrtX": common.SQRT_X, "CV": common.CV, "iSWAP": common.ISWAP,
        "rand1": common.random_unitary(1), "rand2": common.random_unitary(2), "rand3": common.random_unitary(3)}
CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])


def test_sqrt_x_squares_to_x_and_cv_squares_to_cnot():
    assert np.allclose(common.SQRT_X @ common.SQRT_X, [[0, 1], [1, 0]])
    assert np.allclose(common.CV @ common.CV, CNOT)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(MATS))
def test_circuit_matrix_equals_input(impl, name):
    assert np.allclose(load(impl).circuit_matrix(MATS[name]), MATS[name], atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_cv_acts_on_target_only_when_q0_is_1(impl):
    mod = load(impl)
    assert np.allclose(mod.probs(common.CV, "00"), [1, 0, 0, 0])
    assert np.allclose(mod.probs(common.CV, "01"), [0, 1, 0, 0])
    assert np.allclose(mod.probs(common.CV, "10"), [0, 0, 0.5, 0.5])


@pytest.mark.parametrize("impl", IMPLS)
def test_non_unitary_rejected(impl):
    mod = load(impl)
    with pytest.raises(ValueError):
        if impl.startswith("qiskit"):
            from qiskit import QuantumCircuit
            mod.add_custom(QuantumCircuit(1), common.NOT_UNITARY, [0])
        elif impl.startswith("pennylane"):
            mod.circuit_matrix(common.NOT_UNITARY)
        else:
            mod.custom_op(common.NOT_UNITARY, [__import__("cirq").LineQubit(0)])


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", ["sqrtX", "iSWAP", "rand1"])
def test_buggy_hidden_by_symmetric_or_1q_gates(bug, name):
    assert np.allclose(load(bug).circuit_matrix(MATS[name]), MATS[name], atol=1e-9)   # weak test passes


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_asymmetric_gate(bug):
    mod = load(bug)
    M = mod.circuit_matrix(common.CV)
    assert not np.allclose(M, common.CV)
    assert np.allclose(M, common.swap_qubit_order(common.CV))         # control and target swapped
    assert np.allclose(mod.probs(common.CV, "00"), [1, 0, 0, 0])      # |00> still hides it
    assert not np.allclose(mod.probs(common.CV, "01"), [0, 1, 0, 0])  # |01> catches it
