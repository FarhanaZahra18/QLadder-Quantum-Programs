"""BUGGY VARIANT of L1-08 (Cirq).

Bug: passes the angle in DEGREES straight to the gate, which expects RADIANS.
RY(90 degrees) should give P(1) = 0.5, but RY(90 radians) gives P(1) ~ 0.72.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
GATES = {"X": cirq.rx, "Y": cirq.ry, "Z": cirq.rz}


def build_circuit(axis: str = "Y", theta: float = np.pi / 3, start: str = "0") -> cirq.Circuit:
    prep = [cirq.H(Q)] if start == "+" else []
    return cirq.Circuit(*prep, GATES[axis](theta)(Q))  # cirq.ry(theta)(qubit)


def apply(axis: str, theta: float, start: str = "0") -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(axis, theta, start)).final_state_vector


def p1(axis: str, theta: float, start: str = "0") -> float:
    return float(np.abs(apply(axis, theta, start)[1]) ** 2)


def p1_degrees(axis: str, degrees: float) -> float:
    return p1(axis, degrees)  # BUG: should be np.radians(degrees)

