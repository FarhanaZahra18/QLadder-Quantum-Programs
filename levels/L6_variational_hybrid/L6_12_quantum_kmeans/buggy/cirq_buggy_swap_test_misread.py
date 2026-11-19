"""L6-12 BUGGY (cirq): swap_test_misread.

P(ancilla = 0) is used directly as |<a|b>|^2 instead of 2 P0 - 1, so every distance comes out half its
true value. Halving is monotonic, so every "nearest centroid" is the same and the clustering is identical.
Identical states still give distance 0. Only the distance values themselves are wrong.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
SIM = cirq.Simulator(dtype=np.complex128)


def swap_test(a, b) -> cirq.Circuit:
    return cirq.Circuit([cirq.ry(a).on(Q[1]), cirq.ry(b).on(Q[2]), cirq.H(Q[0]),
                         cirq.CSWAP(Q[0], Q[1], Q[2]), cirq.H(Q[0])])


def p0(a, b) -> float:
    s = SIM.simulate(swap_test(a, b), qubit_order=Q).final_state_vector
    return float(np.sum(np.abs(s[:4]) ** 2))            # q0 = 0: first half of the q0-first state


def distance(a, b) -> float:
    overlap2 = p0(a, b)                  # BUG: swap test misread, P(0) taken as |<a|b>|^2 (should be 2 P0 - 1)
    return 1.0 - overlap2


def run():
    return common.kmeans(distance)

