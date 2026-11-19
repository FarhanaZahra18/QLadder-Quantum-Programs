"""L6-12 Quantum k-means with swap-test distances (Qiskit).

Cluster 12 one-qubit states into 3 groups. The distance between a point and a centroid comes from a swap test:
ancilla q0, point on q1, centroid on q2: H, CSWAP, H, then P(q0 = 0) = (1 + |<a|b>|^2) / 2.
The centroid update (mean angle) is classical.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def swap_test(a, b) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.ry(a, 1)
    qc.ry(b, 2)
    qc.h(0)
    qc.cswap(0, 1, 2)
    qc.h(0)
    return qc


def build_circuit():
    return swap_test(common.DATA[0], common.INIT[0])


def p0(a, b) -> float:
    return float(Statevector.from_instruction(swap_test(a, b)).probabilities([0])[0])


def distance(a, b) -> float:
    overlap2 = 2 * p0(a, b) - 1
    return 1.0 - overlap2


def run():
    return common.kmeans(distance)


if __name__ == "__main__":
    print(build_circuit().draw())
    a, b = 0.4, 2.0
    print(f"swap test for angles {a} and {b}: P(q0=0) = {p0(a, b):.4f} -> |<a|b>|^2 = {2 * p0(a, b) - 1:.4f}"
          f" (classical {common.classical_overlap2(a, b):.4f})")
    labels, cents, iters, dist = run()
    print("data angles :", np.round(common.DATA, 3).tolist())
    print("labels      :", labels.tolist(), f"(converged after {iters} assignment rounds)")
    print("centroids   :", np.round(cents, 4).tolist(), " true centres", common.CENTRES)
    print("distance of each point to its centroid:", np.round(dist[np.arange(len(labels)), labels], 4).tolist())
