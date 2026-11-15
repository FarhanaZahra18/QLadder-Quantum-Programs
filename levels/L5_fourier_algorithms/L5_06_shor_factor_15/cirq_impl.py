"""L5-06 Shor's algorithm: factor 15 (Cirq). Same circuit and classical post-processing as qiskit_impl.py.
Controlled U^(2^k): cirq.MatrixGate(matrix).controlled().on(control, *work). Simulated in complex128.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
Q = cirq.LineQubit.range(T + common.N_WORK)
COUNT, WORK = Q[:T], Q[T:]


def build_circuit(a: int = 7) -> cirq.Circuit:
    ops = [cirq.X(WORK[-1]), cirq.H.on_each(*COUNT)]
    for j in range(T):
        ops.append(cirq.MatrixGate(common.mult_matrix(a, 2 ** (T - 1 - j))).controlled().on(COUNT[j], *WORK))
    ops.append(cirq.qft(*COUNT, inverse=True))
    return cirq.Circuit(ops)


def phase_probs(a: int) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(a), qubit_order=Q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2 ** T, 2 ** common.N_WORK).sum(axis=1)


def order_from_m(a: int, m: int):
    """Classical post-processing of one measurement m. Returns r or None."""
    if m == 0:
        return None
    r = Fraction(m, 2 ** T).limit_denominator(common.N).denominator
    for multiple in range(1, common.N + 1):              # denominator may be too small: check and try multiples
        if pow(a, r * multiple, common.N) == 1:
            return r * multiple
    return None


def shor_summary(a: int) -> dict:
    """Probability (over the measured m) of finding the right order, and of getting factors."""
    p = phase_probs(a)
    p_order = sum(p[m] for m in range(2 ** T) if order_from_m(a, m) == common.true_order(a))
    p_factor = sum(p[m] for m in range(2 ** T)
                   if (r := order_from_m(a, m)) and common.factors_from_order(a, r))
    return {"P(order right)": round(float(p_order), 3), "P(factors found)": round(float(p_factor), 3)}


if __name__ == "__main__":
    print("a  | true r | measured m (P)                         | P(order right) | P(factors found) | factors")
    for a in common.BASES:
        p = phase_probs(a)
        ms = {m: round(float(p[m]), 2) for m in range(16) if p[m] > 1e-9}
        s = shor_summary(a)
        f = common.factors_from_order(a, common.true_order(a))
        print(f"{a:2} |   {common.true_order(a)}    | {str(ms):38} |     {s['P(order right)']:.2f}       |      {s['P(factors found)']:.2f}        | {f}")
