"""L5-06 Shor's algorithm: factor 15 (Qiskit).

QUANTUM PART (order finding = phase estimation, L5-04):
  counting q0..q3 (q0 = MSB), work q4..q7 starting in |0001> = 1
  H on counting -> counting qubit j controls U^(2^(3-j)),  U|y> = |a y mod 15>  -> inverse QFT -> m
  The eigenphases of U are s/r, so m/16 ~ s/r for a random s.
CLASSICAL PART:
  continued fractions: m/16 -> s/r (Fraction.limit_denominator(15)); the DENOMINATOR is a guess for r.
  If gcd(s, r) > 1 the guess is too small, so CHECK a^r = 1 (mod 15) and try multiples 2r, 3r, ...
  then factors = gcd(a^(r/2) +- 1, 15).
U is given as a 16x16 permutation matrix (a small hard-coded case); L5-08 builds it from gates.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
COUNT = list(range(T))
WORK = list(range(T, T + common.N_WORK))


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
    qc.x(WORK[-1])                                   # work register = 1
    qc.h(COUNT)
    for j in COUNT:
        U = common.mult_matrix(a, 2 ** (T - 1 - j))
        qc.append(UnitaryGate(U, label=f"x{a}^{2 ** (T - 1 - j)}").control(1), [j] + WORK[::-1])  # little-endian
    inverse_qft(qc, COUNT)
    return qc


def phase_probs(a: int) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(a)).probabilities(COUNT[::-1])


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
    print(build_circuit(7).draw())
    print("a  | true r | measured m (P)                         | P(order right) | P(factors found) | factors")
    for a in common.BASES:
        p = phase_probs(a)
        ms = {m: round(float(p[m]), 2) for m in range(16) if p[m] > 1e-9}
        s = shor_summary(a)
        f = common.factors_from_order(a, common.true_order(a))
        print(f"{a:2} |   {common.true_order(a)}    | {str(ms):38} |     {s['P(order right)']:.2f}       |      {s['P(factors found)']:.2f}        | {f}")
