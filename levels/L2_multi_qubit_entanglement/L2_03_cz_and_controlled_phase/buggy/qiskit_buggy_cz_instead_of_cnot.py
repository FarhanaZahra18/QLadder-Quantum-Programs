"""BUGGY VARIANT of L2-03 (Qiskit).

Bug: CZ used where a CNOT was meant (the H gates around the target are missing).
On |10> a CNOT gives |11>, but this gives |10>: no flip at all, just an invisible sign on |11>.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator


def build_circuit(gate: str = "cnot_from_cz", control: int = 0, target: int = 1, phi: float = np.pi) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if gate == "cz":
        qc.cz(control, target)
    elif gate == "cp":
        qc.cp(phi, control, target)
    elif gate == "cnot_from_cz":
        qc.cz(control, target)  # BUG: H gates on the target are missing, this is just CZ
    elif gate == "cnot":
        qc.cx(control, target)
    return qc


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return Operator(build_circuit(gate, control, target, phi)).reverse_qargs().data  # qubit-0-first

