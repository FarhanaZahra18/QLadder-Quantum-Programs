"""L1-08 Rotation gates RX, RY, RZ (Qiskit).

Rotations turn the qubit by any angle theta (in RADIANS) around the X, Y or Z axis.
From |0>:  RX and RY give P(1) = sin^2(theta/2);  RZ only changes phase, so P(1) stays 0.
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
    return p1(axis, np.radians(degrees))  # gates expect radians: convert first


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("theta      RX|0> P(1)   RY|0> P(1)   RZ|0> P(1)")
    for name, t in [("0", 0), ("pi/3", np.pi / 3), ("pi/2", np.pi / 2), ("pi", np.pi), ("2pi", 2 * np.pi)]:
        print(f"{name:<8} {p1('X', t):>10.3f} {p1('Y', t):>12.3f} {p1('Z', t):>12.3f}")
    print("\nRX(pi)|0> =", apply("X", np.pi), "  (= -i|1>: X plus a global phase)")
    print("RX(2pi)|0> =", apply("X", 2 * np.pi), "  (= -|0>: a full turn gives a minus sign!)")
    print("RZ(pi/2)|+> =", apply("Z", np.pi / 2, "+"), "  (phase changes, P(1) stays 0.5)")
