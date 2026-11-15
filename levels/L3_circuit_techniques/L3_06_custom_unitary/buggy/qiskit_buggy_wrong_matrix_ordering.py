"""L3-06 BUGGY (qiskit): wrong_matrix_ordering.

The matrix is placed on the qubits in the wrong order, so q0 and q1 swap roles.
Symmetric gates (iSWAP, SWAP, CZ) and 1-qubit gates hide it; controlled-V reveals it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def add_custom(qc: QuantumCircuit, U, qubits, label="U"):
    U = common.require_unitary(U)
    qc.unitary(U, list(qubits), label=label)  # BUG: not reversed; Qiskit reads U little-endian


def build_circuit(U=common.CV, input_bits: str = "10") -> QuantumCircuit:
    n = int(np.log2(len(U)))
    qc = QuantumCircuit(n)
    for i, b in enumerate(input_bits):
        if b == "1":
            qc.x(i)
    qc.barrier()
    add_custom(qc, U, list(range(n)), label="CV")
    return qc


def circuit_matrix(U):
    """Matrix of the custom-gate circuit, converted to qubit-0-first."""
    n = int(np.log2(len(U)))
    qc = QuantumCircuit(n)
    add_custom(qc, U, list(range(n)))
    return Operator(qc).reverse_qargs().data


def probs(U, input_bits: str):
    """Output probabilities, qubit-0-first order."""
    sv = Statevector.from_instruction(build_circuit(U, input_bits))
    return sv.reverse_qargs().probabilities()
