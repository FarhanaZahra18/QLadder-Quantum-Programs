"""L1-10 Bloch sphere (Qiskit).

Every one-qubit state (ignoring global phase) is a point on a sphere.
Its coordinates are the expectation values of X, Y, Z:
    Bloch vector = (<X>, <Y>, <Z>)
|0> is the north pole (0, 0, 1), |1> the south pole, |+> points along x, |+i> along y.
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
    return np.array([sv.expectation_value(Pauli(p)).real for p in "XYZ"])


def bloch_vector(state: str) -> np.ndarray:
    return _bloch(build_circuit(state))


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    return _bloch(build_angles(theta, phi))


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in PREP:
        print(f"|{s:>2}>  ->  (x, y, z) = {bloch_vector(s)}")
    print(f"RY(pi/3) then P(pi/4)  ->  {bloch_vector_angles(np.pi / 3, np.pi / 4)}")
