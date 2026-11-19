"""L6-12 BUGGY (qiskit): swap_test_misread.

P(ancilla = 0) is used directly as |<a|b>|^2 instead of 2 P0 - 1, so every distance comes out half its
true value. Halving is monotonic, so every "nearest centroid" is the same and the clustering is identical.
Identical states still give distance 0. Only the distance values themselves are wrong.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_12_common", Path(__file__).parent.parent / "common.py")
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
    overlap2 = p0(a, b)                  # BUG: swap test misread, P(0) taken as |<a|b>|^2 (should be 2 P0 - 1)
    return 1.0 - overlap2


def run():
    return common.kmeans(distance)

