"""BUGGY VARIANT of L2-04 (Qiskit).

Bug: all three CNOTs point the same way (copy-paste). Three identical CNOTs = one CNOT, not a SWAP.
Input |01> should become |10>, but stays |01>.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector


def build_circuit(gate: str = "swap_from_cnots") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if gate == "swap":
        qc.swap(0, 1)
    elif gate == "swap_from_cnots":
        qc.cx(0, 1)
        qc.cx(0, 1)  # BUG: middle CNOT must be reversed: qc.cx(1, 0)
        qc.cx(0, 1)
    return qc


def unitary(gate: str) -> np.ndarray:
    return Operator(build_circuit(gate)).reverse_qargs().data


def move_plus_state(gate: str = "swap") -> np.ndarray:
    """Put |+> on qubit 0, |0> on qubit 1, then SWAP. Returns the state (qubit-0-first)."""
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.compose(build_circuit(gate), inplace=True)
    return Statevector.from_instruction(qc).reverse_qargs().data

