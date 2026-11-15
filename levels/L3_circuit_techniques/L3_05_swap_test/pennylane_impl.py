"""L3-05 Swap test (PennyLane). q0 ancilla, q1 state a, q2 state b.
controlled-SWAP is qml.CSWAP(wires=[ancilla, a, b]). Shots via @qml.set_shots.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(a, b):
    for w, (theta, phi) in ((1, a), (2, b)):
        qml.RY(theta, wires=w)
        qml.PhaseShift(phi, wires=w)
    qml.Hadamard(wires=0)
    qml.CSWAP(wires=[0, 1, 2])
    qml.Hadamard(wires=0)


def p0(a, b) -> float:
    @qml.qnode(qml.device("default.qubit", wires=3))
    def circuit():
        _ops(a, b)
        return qml.probs(wires=0)
    return float(circuit()[0])


def estimate_overlap(a, b, shots: int = 4000, seed: int = 42) -> float:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=3, seed=seed))
    def circuit():
        _ops(a, b)
        return qml.probs(wires=0)
    return 2 * float(circuit()[0]) - 1


if __name__ == "__main__":
    print("pair            | |<a|b>|^2 | P(0) exact | estimate (4000 shots)")
    for name, (a, b) in common.PAIRS.items():
        print(f"{name:15} | {common.overlap_sq(a, b):9.3f} | {p0(a, b):10.3f} | {estimate_overlap(a, b):.3f}")
