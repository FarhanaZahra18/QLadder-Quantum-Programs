"""L3-06 BUGGY (cirq): wrong_matrix_ordering.

The matrix is placed on the qubits in the wrong order, so q0 and q1 swap roles.
Symmetric gates (iSWAP, SWAP, CZ) and 1-qubit gates hide it; controlled-V reveals it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def custom_op(U, qubits, label="U"):
    U = common.require_unitary(U)
    return cirq.MatrixGate(U, name=label).on(*reversed(list(qubits)))  # BUG: qubits reversed; Cirq is qubit-0-first


def build_circuit(U=common.CV, input_bits: str = "10") -> cirq.Circuit:
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    prep = [cirq.X(q[i]) for i, b in enumerate(input_bits) if b == "1"]
    return cirq.Circuit(*prep, custom_op(U, q, "CV"))


def circuit_matrix(U):
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    return cirq.Circuit(custom_op(U, q)).unitary(qubit_order=q)


def probs(U, input_bits: str):
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    sv = cirq.Simulator().simulate(build_circuit(U, input_bits), qubit_order=q).final_state_vector
    return np.abs(sv) ** 2
