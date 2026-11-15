"""L5-06 BUGGY (pennylane): order_not_verified.

The continued-fraction denominator is taken as the order r without checking a^r = 1 (mod 15).
When the measured s/r reduces (e.g. 8/16 = 1/2 while r = 4) the order comes out too small.
The quantum part is correct, and the factors 3 and 5 are often STILL found by luck.
"""
import importlib.util
from fractions import Fraction
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T = common.T_COUNT
COUNT = list(range(T))
WORK = list(range(T, T + common.N_WORK))
dev = qml.device("default.qubit", wires=T + common.N_WORK)


@qml.qnode(dev)
def _circuit(a):
    qml.PauliX(wires=WORK[-1])
    for j in COUNT:
        qml.Hadamard(wires=j)
    for j in COUNT:
        qml.ControlledQubitUnitary(common.mult_matrix(a, 2 ** (T - 1 - j)), wires=[j] + WORK)
    qml.adjoint(qml.QFT)(wires=COUNT)
    return qml.probs(wires=COUNT)


def phase_probs(a: int) -> np.ndarray:
    return np.asarray(_circuit(a))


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
