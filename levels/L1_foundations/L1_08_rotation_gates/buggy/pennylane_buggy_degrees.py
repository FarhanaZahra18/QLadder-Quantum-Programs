"""BUGGY VARIANT of L1-08 (PennyLane).

Bug: passes the angle in DEGREES straight to the gate, which expects RADIANS.
RY(90 degrees) should give P(1) = 0.5, but RY(90 radians) gives P(1) ~ 0.72.
"""
import numpy as np
import pennylane as qml

GATES = {"X": qml.RX, "Y": qml.RY, "Z": qml.RZ}


def apply(axis: str, theta: float, start: str = "0") -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        if start == "+":
            qml.Hadamard(wires=0)
        GATES[axis](theta, wires=0)  # qml.RY(theta, wires=0)
        return qml.state()

    return np.asarray(circuit())


def p1(axis: str, theta: float, start: str = "0") -> float:
    return float(np.abs(apply(axis, theta, start)[1]) ** 2)


def p1_degrees(axis: str, degrees: float) -> float:
    return p1(axis, degrees)  # BUG: should be np.radians(degrees)

