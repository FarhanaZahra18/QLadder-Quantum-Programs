"""L5-08 Modular exponentiation from real gates (PennyLane). Same construction as qiskit_impl.py:
controlled-SWAPs (qml.CSWAP) rotate the bits, CNOTs negate. Inverse QFT: qml.adjoint(qml.QFT).
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
COUNT = list(range(T))
WORK = list(range(T, T + common.N_WORK))


def controlled_mult(ctrl, w, a: int):
    k, negate = common.RECIPE[a % common.N]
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



if __name__ == "__main__":
    print("multiply by 7 (gates), y -> 7y mod 15:", mult_table(7))
    print("control off leaves y unchanged:", mult_table(7, ctrl_on=False) == {y: y for y in common.GROUP})
    print("a  | true r | peaks (P)                              | P(order right)")
    for a in common.BASES:
        p = phase_probs(a)
        print(f"{a:2} |   {common.true_order(a)}    | {str({m: round(float(p[m]), 2) for m in range(16) if p[m] > 1e-9}):38} | {p_order_right(a)}")
