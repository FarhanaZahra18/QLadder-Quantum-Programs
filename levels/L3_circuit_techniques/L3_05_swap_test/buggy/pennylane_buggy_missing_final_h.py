"""L3-05 BUGGY (pennylane): missing_final_h.

The final H on the ancilla is forgotten, so P(0) = 1/2 for EVERY pair and the
overlap estimate is always ~0. Orthogonal pairs (true answer 0) hide the bug.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(a, b):
    for w, (theta, phi) in ((1, a), (2, b)):
        qml.RY(theta, wires=w)
        qml.PhaseShift(phi, wires=w)
    qml.Hadamard(wires=0)
    qml.CSWAP(wires=[0, 1, 2])
    pass  # BUG: final H on the ancilla missing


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
