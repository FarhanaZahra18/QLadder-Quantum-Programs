"""L5-08 BUGGY (cirq): negation_step_missing.

The "multiply by -1" (X on every work qubit) is left out, so x7 becomes x8, x11 becomes x4,
x13 becomes x2 and x14 becomes x1. The multiplication is WRONG, yet Shor still finds the right order
for every a except 14, because a and -a have the same order mod 15 in all other cases.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
Q = cirq.LineQubit.range(T + common.N_WORK)
COUNT, WORK = Q[:T], Q[T:]


def controlled_mult(ctrl, w, a: int):
    k, negate = common.RECIPE[a % common.N][0], False     # BUG: negation step dropped (x7 becomes x8, x13 becomes x2, ...)
    ops = []
    for _ in range(k):
        ops += [cirq.CSWAP(ctrl, w[0], w[1]), cirq.CSWAP(ctrl, w[1], w[2]), cirq.CSWAP(ctrl, w[2], w[3])]
    if negate:
        ops += [cirq.CNOT(ctrl, q) for q in w]
    return ops


def _sim(circuit, qubits):
    return cirq.Simulator(dtype=np.complex128).simulate(circuit, qubit_order=qubits).final_state_vector


def mult_table(a: int, ctrl_on: bool = True) -> dict[int, int]:
    q = cirq.LineQubit.range(5)
    out = {}
    for y in common.GROUP:
        bits = ([1] if ctrl_on else [0]) + [int(c) for c in format(y, "04b")]
        c = cirq.Circuit([cirq.X(q[i]) for i, b in enumerate(bits) if b] + controlled_mult(q[0], q[1:], a),
                         cirq.I.on_each(*q))
        out[y] = int(np.argmax(np.abs(_sim(c, q)))) & 0b1111
    return out


def build_circuit(a: int = 7) -> cirq.Circuit:
    ops = [cirq.X(WORK[-1]), cirq.H.on_each(*COUNT)]
    for j in range(T):
        ops += controlled_mult(COUNT[j], WORK, pow(a, 2 ** (T - 1 - j), common.N))
    ops.append(cirq.qft(*COUNT, inverse=True))
    return cirq.Circuit(ops)


def phase_probs(a: int) -> np.ndarray:
    return (np.abs(_sim(build_circuit(a), Q)) ** 2).reshape(2 ** T, 2 ** common.N_WORK).sum(axis=1)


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
