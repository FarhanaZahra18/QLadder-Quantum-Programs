"""L5-01 Quantum Fourier Transform (PennyLane).
Hand-built with qml.Hadamard, qml.ControlledPhaseShift and qml.SWAP; built-in qml.QFT is already
qubit-0-first (wire 0 = most significant bit), so it needs no reversing.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS


def qft(n: int = N):
    for j in range(n):
        qml.Hadamard(wires=j)
        for k in range(j + 1, n):
            qml.ControlledPhaseShift(2 * np.pi / 2 ** (k - j + 1), wires=[k, j])
    for i in range(n // 2):
        qml.SWAP(wires=[i, n - 1 - i])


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


if __name__ == "__main__":
    print("hand-built QFT == DFT matrix:", np.allclose(qft_matrix(), common.dft()))
    print("built-in qml.QFT == DFT:", np.allclose(builtin_matrix(), common.dft()))
    print("QFT|000>: probabilities", np.round(qft_probs(np.eye(8)[0]), 3), "(uniform)")
    print("QFT|101>: amplitudes   ", np.round(qft_matrix()[:, 5], 3))
    for r in (2, 4):
        p = qft_probs(common.periodic_state(r))
        print(f"period r = {r}: peaks at {[k for k in range(8) if p[k] > 1e-9]}  (multiples of N/r = {8 // r})")
