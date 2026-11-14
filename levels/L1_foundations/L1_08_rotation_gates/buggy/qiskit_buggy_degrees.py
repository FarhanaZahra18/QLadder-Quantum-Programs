"""BUGGY VARIANT of L1-08 (Qiskit).

Bug: passes the angle in DEGREES straight to the gate, which expects RADIANS.
RY(90 degrees) should give P(1) = 0.5, but RY(90 radians) gives P(1) ~ 0.72.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {"X": QuantumCircuit.rx, "Y": QuantumCircuit.ry, "Z": QuantumCircuit.rz}


def build_circuit(axis: str = "Y", theta: float = np.pi / 3, start: str = "0") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    if start == "+":
        qc.h(0)
        qc.barrier()
    GATES[axis](qc, theta, 0)  # angle comes FIRST in Qiskit: qc.ry(theta, qubit)
    return qc


def apply(axis: str, theta: float, start: str = "0") -> np.ndarray:
    return Statevector.from_instruction(build_circuit(axis, theta, start)).data


def p1(axis: str, theta: float, start: str = "0") -> float:
    return float(np.abs(apply(axis, theta, start)[1]) ** 2)


def p1_degrees(axis: str, degrees: float) -> float:
    return p1(axis, degrees)  # BUG: should be np.radians(degrees)

