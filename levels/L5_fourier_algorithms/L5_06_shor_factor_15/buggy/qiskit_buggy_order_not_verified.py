"""L5-06 BUGGY (qiskit): order_not_verified.

The continued-fraction denominator is taken as the order r without checking a^r = 1 (mod 15).
When the measured s/r reduces (e.g. 8/16 = 1/2 while r = 4) the order comes out too small.
The quantum part is correct, and the factors 3 and 5 are often STILL found by luck.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_06_common", Path(__file__).parent.parent / "common.py")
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
    return r                                             # BUG: denominator taken as r without checking a^r = 1 (mod 15)


def shor_summary(a: int) -> dict:
    """Probability (over the measured m) of finding the right order, and of getting factors."""
    p = phase_probs(a)
    p_order = sum(p[m] for m in range(2 ** T) if order_from_m(a, m) == common.true_order(a))
    p_factor = sum(p[m] for m in range(2 ** T)
                   if (r := order_from_m(a, m)) and common.factors_from_order(a, r))
    return {"P(order right)": round(float(p_order), 3), "P(factors found)": round(float(p_factor), 3)}
