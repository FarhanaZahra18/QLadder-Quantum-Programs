"""BUGGY VARIANT of L1-10 (Qiskit).

Bug: Y and Z axes swapped when building the Bloch vector.
|0> lands on the y axis instead of the north pole.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Pauli, Statevector

# The six "cardinal" states and how to make them from |0>
PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["x", "h"], "+i": ["h", "s"], "-i": ["h", "sdg"]}


def build_circuit(state: str = "+i") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for g in PREP[state]:
        getattr(qc, g)(0)
    return qc


def build_angles(theta: float, phi: float) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.ry(theta, 0)   # tilt down from the north pole by theta
    qc.p(phi, 0)      # turn around the z axis by phi
    return qc


def _bloch(qc: QuantumCircuit) -> np.ndarray:
    sv = Statevector.from_instruction(qc)
    return np.array([sv.expectation_value(Pauli(p)).real for p in "XZY"])  # BUG: axes in wrong order, should be "XYZ"


def bloch_vector(state: str) -> np.ndarray:
    return _bloch(build_circuit(state))


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    return _bloch(build_angles(theta, phi))

