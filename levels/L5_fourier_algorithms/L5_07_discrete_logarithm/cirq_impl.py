"""L5-07 Discrete logarithm, tiny case (Cirq). Same circuit and classical step as qiskit_impl.py.
Controlled multiplication: cirq.MatrixGate(matrix).controlled().on(control, *work); inverse QFT: cirq.qft(inverse=True).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(7)
A, B, WORK = Q[0:2], Q[2:4], Q[4:7]


def build_circuit(x: int = 3) -> cirq.Circuit:
    h = common.h_of(x)
    ops = [cirq.X(WORK[-1]), cirq.H.on_each(*A, *B)]
    for reg, base in ((A, common.G), (B, h)):
        for j, ctrl in enumerate(reg):
            k = pow(base, 2 ** (len(reg) - 1 - j), common.P)
            ops.append(cirq.MatrixGate(common.mult_matrix(k)).controlled().on(ctrl, *WORK))
    ops += [cirq.qft(*A, inverse=True), cirq.qft(*B, inverse=True)]
    return cirq.Circuit(ops)


def outcome_probs(x: int) -> dict[tuple[int, int], float]:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(x), qubit_order=Q).final_state_vector
    p = (np.abs(sv) ** 2).reshape(16, 8).sum(axis=1)
    return {(k >> 2, k & 3): round(float(v), 6) for k, v in enumerate(p) if v > 1e-9}


def solve(c: int, d: int, h: int):
    """Classical step for one measured (c, d). Returns x or None."""
    r = common.R
    if np.gcd(c, r) != 1:
        return None                                        # c not invertible mod r: try again
    x = (d * pow(c, -1, r)) % r
    return x if pow(common.G, x, common.P) == h else None


def p_success(x: int) -> float:
    h = common.h_of(x)
    return round(sum(p for (c, d), p in outcome_probs(x).items() if solve(c, d, h) == x), 6)


if __name__ == "__main__":
    print("x | h = 2^x mod 5 | outcomes (c, d): P                       | P(x found)")
    for x in range(4):
        print(f"{x} |       {common.h_of(x)}       | {str(outcome_probs(x)):40} | {p_success(x)}")
