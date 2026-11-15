"""L5-01 BUGGY (pennylane): missing_final_swaps.

The final SWAPs are left out, so the output bits come out in REVERSED order.
For any basis input the probabilities are still uniform (1/8 each), so probability-only
tests and the classic "QFT of |000>" test pass. A periodic input reveals it.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS


def qft(n: int = N):
    for j in range(n):
        qml.Hadamard(wires=j)
        for k in range(j + 1, n):
            qml.ControlledPhaseShift(2 * np.pi / 2 ** (k - j + 1), wires=[k, j])
    for i in range(n // 2):
        pass                                       # BUG: final swaps missing; output bits come out reversed


def qft_matrix(n: int = N) -> np.ndarray:
    return qml.matrix(lambda: qft(n), wire_order=list(range(n)))()


def builtin_matrix(n: int = N) -> np.ndarray:
    return qml.matrix(qml.QFT(wires=range(n)), wire_order=list(range(n)))


def qft_probs(input_state) -> np.ndarray:
    @qml.qnode(qml.device("default.qubit", wires=N))
    def circuit():
        qml.StatePrep(np.asarray(input_state, dtype=complex), wires=range(N))
        qft()
        return qml.probs(wires=range(N))
    return np.asarray(circuit())
