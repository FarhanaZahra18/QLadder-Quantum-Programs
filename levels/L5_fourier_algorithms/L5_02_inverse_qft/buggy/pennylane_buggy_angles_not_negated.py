"""L5-02 BUGGY (pennylane): angles_not_negated.

The gates are reversed correctly but the controlled-phase angles keep their + sign.
Phase readout then returns -m mod 8 instead of m, EXCEPT for phi = 0 and phi = 1/2,
where e^(i theta) = +-1 and the sign of the angle cannot matter.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent.parent / "common.py")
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


def inverse_qft(n: int = N):
    for i in range(n // 2):
        qml.SWAP(wires=[i, n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qml.ControlledPhaseShift(2 * np.pi / 2 ** (k - j + 1), wires=[k, j])    # BUG: angle not negated
        qml.Hadamard(wires=j)


def iqft_matrix(n: int = N) -> np.ndarray:
    return qml.matrix(lambda: inverse_qft(n), wire_order=list(range(n)))()


def builtin_iqft_matrix(n: int = N) -> np.ndarray:
    return qml.matrix(qml.adjoint(qml.QFT(wires=range(n))), wire_order=list(range(n)))


def roundtrip_matrix(n: int = N) -> np.ndarray:
    def both():
        qft(n)
        inverse_qft(n)
    return qml.matrix(both, wire_order=list(range(n)))()


def readout_probs(phi: float) -> np.ndarray:
    @qml.qnode(qml.device("default.qubit", wires=N))
    def circuit():
        for j, a in enumerate(common.phase_angles(phi)):
            qml.Hadamard(wires=j)
            qml.PhaseShift(a, wires=j)
        inverse_qft()
        return qml.probs(wires=range(N))
    return np.asarray(circuit())
