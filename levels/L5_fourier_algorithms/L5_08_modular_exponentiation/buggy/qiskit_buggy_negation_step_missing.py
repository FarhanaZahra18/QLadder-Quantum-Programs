"""L5-08 BUGGY (qiskit): negation_step_missing.

The "multiply by -1" (X on every work qubit) is left out, so x7 becomes x8, x11 becomes x4,
x13 becomes x2 and x14 becomes x1. The multiplication is WRONG, yet Shor still finds the right order
for every a except 14, because a and -a have the same order mod 15 in all other cases.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
COUNT = list(range(T))
WORK = list(range(T, T + common.N_WORK))


def controlled_mult(qc, ctrl, w, a: int):
    """|y> -> |a y mod 15> on work qubits w when ctrl = 1 (y in the group)."""
    k, negate = common.RECIPE[a % common.N][0], False     # BUG: negation step dropped (x7 becomes x8, x13 becomes x2, ...)
    for _ in range(k):
        qc.cswap(ctrl, w[0], w[1])
        qc.cswap(ctrl, w[1], w[2])
        qc.cswap(ctrl, w[2], w[3])
    if negate:
        for q in w:
            qc.cx(ctrl, q)


def mult_table(a: int, ctrl_on: bool = True) -> dict[int, int]:
    """Run the gate circuit on each basis y of the group and read the result."""
    out = {}
    for y in common.GROUP:
        qc = QuantumCircuit(1 + common.N_WORK)
        if ctrl_on:
            qc.x(0)
        for i, b in enumerate(format(y, "04b")):
            if b == "1":
                qc.x(1 + i)
        controlled_mult(qc, 0, [1, 2, 3, 4], a)
        probs = Statevector.from_instruction(qc).probabilities_dict()
        out[y] = int(max(probs, key=probs.get)[::-1][1:], 2)
    return out


def inverse_qft(qc, q):
    n = len(q)
    for i in range(n // 2):
        qc.swap(q[i], q[n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
        qc.h(q[j])


def build_circuit(a: int = 7) -> QuantumCircuit:
    qc = QuantumCircuit(T + common.N_WORK)
    qc.x(WORK[-1])                                       # work = 1
    qc.h(COUNT)
    for j in COUNT:
        controlled_mult(qc, j, WORK, pow(a, 2 ** (T - 1 - j), common.N))
    inverse_qft(qc, COUNT)
    return qc


def phase_probs(a: int) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(a)).probabilities(COUNT[::-1])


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


def gate_counts(a: int = 7) -> dict:
    qc = QuantumCircuit(1 + common.N_WORK)
    controlled_mult(qc, 0, [1, 2, 3, 4], a)
    return dict(qc.count_ops())
