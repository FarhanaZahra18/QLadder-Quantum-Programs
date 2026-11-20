"""L8-08 BUGGY (pennylane): wrong_matrix_inverted.

Mitigation solves with the TRANSPOSED calibration matrix (rows and columns mixed up). If both readout
errors are equal (P(1|0) = P(0|1)) and there is no crosstalk, the matrix is symmetric and nothing changes.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)


@qml.qnode(dev)
def _probs(name):
    if name == "bell":
        qml.Hadamard(wires=0)
        qml.CNOT(wires=[0, 1])
    elif name == "ry":
        qml.RY(1.2, wires=0)
        qml.RY(0.8, wires=1)
    else:
        for q, b in enumerate(name):
            if b == "1":
                qml.PauliX(wires=q)
    return qml.probs(wires=[0, 1])


def true_probs(name: str) -> np.ndarray:
    return np.asarray(_probs(name))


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


