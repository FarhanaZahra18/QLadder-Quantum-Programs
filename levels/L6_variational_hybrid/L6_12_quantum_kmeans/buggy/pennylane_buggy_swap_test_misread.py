"""L6-12 BUGGY (pennylane): swap_test_misread.

P(ancilla = 0) is used directly as |<a|b>|^2 instead of 2 P0 - 1, so every distance comes out half its
true value. Halving is monotonic, so every "nearest centroid" is the same and the clustering is identical.
Identical states still give distance 0. Only the distance values themselves are wrong.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


@qml.qnode(qml.device("default.qubit", wires=3))
def swap_test(a, b):
    qml.RY(a, wires=1)
    qml.RY(b, wires=2)
    qml.Hadamard(wires=0)
    qml.CSWAP(wires=[0, 1, 2])
    qml.Hadamard(wires=0)
    return qml.probs(wires=0)


def p0(a, b) -> float:
    return float(swap_test(a, b)[0])


def distance(a, b) -> float:
    overlap2 = p0(a, b)                  # BUG: swap test misread, P(0) taken as |<a|b>|^2 (should be 2 P0 - 1)
    return 1.0 - overlap2


def run():
    return common.kmeans(distance)

