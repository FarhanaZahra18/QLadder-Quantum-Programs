"""L8-08 BUGGY (cirq): wrong_matrix_inverted.

Mitigation solves with the TRANSPOSED calibration matrix (rows and columns mixed up). If both readout
errors are equal (P(1|0) = P(0|1)) and there is no crosstalk, the matrix is symmetric and nothing changes.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def prepare(name: str) -> cirq.Circuit:
    if name == "bell":
        ops = [cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])]
    elif name == "ry":
        ops = [cirq.ry(1.2).on(Q[0]), cirq.ry(0.8).on(Q[1])]
    else:
        ops = [cirq.X(Q[q]) if b == "1" else cirq.I(Q[q]) for q, b in enumerate(name)]
    return cirq.Circuit(ops + [cirq.I(q) for q in Q])


def true_probs(name: str) -> np.ndarray:
    return np.abs(SIM.simulate(prepare(name), qubit_order=Q).final_state_vector) ** 2


def full_calibration(**noise) -> np.ndarray:
    return np.column_stack([common.measure(true_probs(b), **noise) for b in common.BASIS])


def tensored_calibration(**noise) -> np.ndarray:
    zero, one = common.measure(true_probs("00"), **noise), common.measure(true_probs("11"), **noise)
    mats = [np.column_stack([common.marginal(zero, q), common.marginal(one, q)]) for q in (0, 1)]
    return np.kron(mats[0], mats[1])


def mitigate(A: np.ndarray, measured) -> np.ndarray:
    return np.linalg.solve(A.T, measured)                       # BUG: inverts the transposed matrix


def report(**noise) -> dict:
    A_full, A_tens = full_calibration(**noise), tensored_calibration(**noise)
    out = {}
    for name in ("bell", "ry"):
        ideal = true_probs(name)
        q = common.measure(ideal, **noise)
        out[name] = {"ideal": ideal, "raw": q, "full": mitigate(A_full, q), "tensored": mitigate(A_tens, q)}
    return out


