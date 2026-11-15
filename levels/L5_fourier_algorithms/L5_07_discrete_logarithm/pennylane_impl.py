"""L5-07 Discrete logarithm, tiny case (PennyLane). Same circuit and classical step as qiskit_impl.py.
Controlled multiplication: qml.ControlledQubitUnitary(matrix, wires=[control] + work); inverse QFT: qml.adjoint(qml.QFT).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A = [0, 1]
B = [2, 3]
WORK = [4, 5, 6]
dev = qml.device("default.qubit", wires=7)


@qml.qnode(dev)
def _circuit(x):
    h = common.h_of(x)
    qml.PauliX(wires=WORK[-1])
    for w in A + B:
        qml.Hadamard(wires=w)
    for reg, base in ((A, common.G), (B, h)):
        for j, ctrl in enumerate(reg):
            k = pow(base, 2 ** (len(reg) - 1 - j), common.P)
            qml.ControlledQubitUnitary(common.mult_matrix(k), wires=[ctrl] + WORK)
    qml.adjoint(qml.QFT)(wires=A)
    qml.adjoint(qml.QFT)(wires=B)
    return qml.probs(wires=A + B)


def outcome_probs(x: int) -> dict[tuple[int, int], float]:
    p = np.asarray(_circuit(x))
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
