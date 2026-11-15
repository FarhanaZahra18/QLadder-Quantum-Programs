"""L5-08 BUGGY (pennylane): negation_step_missing.

The "multiply by -1" (X on every work qubit) is left out, so x7 becomes x8, x11 becomes x4,
x13 becomes x2 and x14 becomes x1. The multiplication is WRONG, yet Shor still finds the right order
for every a except 14, because a and -a have the same order mod 15 in all other cases.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
COUNT = list(range(T))
WORK = list(range(T, T + common.N_WORK))


def controlled_mult(ctrl, w, a: int):
    k, negate = common.RECIPE[a % common.N][0], False     # BUG: negation step dropped (x7 becomes x8, x13 becomes x2, ...)
    for _ in range(k):
        qml.CSWAP(wires=[ctrl, w[0], w[1]])
        qml.CSWAP(wires=[ctrl, w[1], w[2]])
        qml.CSWAP(wires=[ctrl, w[2], w[3]])
    if negate:
        for q in w:
            qml.CNOT(wires=[ctrl, q])


def mult_table(a: int, ctrl_on: bool = True) -> dict[int, int]:
    dev = qml.device("default.qubit", wires=1 + common.N_WORK)

    @qml.qnode(dev)
    def node(y):
        qml.BasisState(np.array([int(ctrl_on)] + [int(c) for c in format(y, "04b")]), wires=range(5))
        controlled_mult(0, [1, 2, 3, 4], a)
        return qml.probs(wires=[1, 2, 3, 4])

    return {y: int(np.argmax(node(y))) for y in common.GROUP}


@qml.qnode(qml.device("default.qubit", wires=T + common.N_WORK))
def _shor(a):
    qml.PauliX(wires=WORK[-1])
    for j in COUNT:
        qml.Hadamard(wires=j)
    for j in COUNT:
        controlled_mult(j, WORK, pow(a, 2 ** (T - 1 - j), common.N))
    qml.adjoint(qml.QFT)(wires=COUNT)
    return qml.probs(wires=COUNT)


def phase_probs(a: int) -> np.ndarray:
    return np.asarray(_shor(a))


def order_from_m(a: int, m: int):
    if m == 0:
        return None
    r = Fraction(m, 2 ** T).limit_denominator(common.N).denominator
    for multiple in range(1, common.N + 1):
        if pow(a, r * multiple, common.N) == 1:
            return r * multiple
    return None


def p_order_right(a: int) -> float:
    p = phase_probs(a)
    return round(float(sum(p[m] for m in range(2 ** T) if order_from_m(a, m) == common.true_order(a))), 6)
