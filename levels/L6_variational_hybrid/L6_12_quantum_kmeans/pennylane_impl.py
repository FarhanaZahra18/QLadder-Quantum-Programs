"""L6-12 Quantum k-means with swap-test distances (PennyLane). Same swap test and k-means as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_12_common", Path(__file__).parent / "common.py")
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
    overlap2 = 2 * p0(a, b) - 1
    return 1.0 - overlap2


def run():
    return common.kmeans(distance)


if __name__ == "__main__":
    print(qml.draw(swap_test)(common.DATA[0], common.INIT[0]))
    labels, cents, iters, dist = run()
    print("labels      :", labels.tolist(), f"(converged after {iters} assignment rounds)")
    print("centroids   :", np.round(cents, 4).tolist())
