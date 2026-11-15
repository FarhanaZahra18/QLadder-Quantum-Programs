"""L5-04 BUGGY (pennylane): controlled_powers_reversed.

Counting qubit j applies U^(2^j) instead of U^(2^(n-1-j)): the layout of textbook code
written for Qiskit's little-endian order, used here where q0 is the MOST significant bit.
phi = 0 is still exact, and for phi = 3/8 and 5/8 the right answer is still the MOST LIKELY
outcome (P = 0.73), so "argmax" tests pass. Exact-probability tests catch it.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
TGT = N
dev = qml.device("default.qubit", wires=N + 1)


@qml.qnode(dev)
def _qpe(U, psi):
    if psi in ("1", "-"):
        qml.PauliX(wires=TGT)
    if psi in ("+", "-"):
        qml.Hadamard(wires=TGT)
    for j in range(N):
        qml.Hadamard(wires=j)
    for j in range(N):
        power = 2 ** j                       # BUG: powers reversed (little-endian textbook layout, but q0 is the MSB here)
        for _ in range(power):
            qml.ControlledQubitUnitary(U, wires=[j, TGT])
    qml.adjoint(qml.QFT)(wires=range(N))
    return qml.probs(wires=range(N))


def estimate_probs(U, psi: str) -> np.ndarray:
    return np.asarray(_qpe(U, psi))


def estimate(U, psi: str) -> float:
    return int(np.argmax(estimate_probs(U, psi))) / 2 ** N
