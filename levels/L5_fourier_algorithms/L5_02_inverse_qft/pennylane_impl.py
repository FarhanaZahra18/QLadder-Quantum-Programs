"""L5-02 Inverse QFT (PennyLane). Hand-built (reverse order, negated angles);
the built-in equivalent is qml.adjoint(qml.QFT)(wires=...).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent / "common.py")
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
            qml.ControlledPhaseShift(-2 * np.pi / 2 ** (k - j + 1), wires=[k, j])   # negated angle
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


if __name__ == "__main__":
    print("QFT-dagger == DFT-dagger:", np.allclose(iqft_matrix(), common.dft().conj().T))
    print("QFT then QFT-dagger == identity:", np.allclose(roundtrip_matrix(), np.eye(8)))
    print("phase readout, phi = m/8 (exact):")
    for m in range(8):
        p = readout_probs(m / 8)
        print(f"   phi = {m}/8 -> measured {int(np.argmax(p))} with P = {p.max():.3f}")
    p = readout_probs(0.3)
    print("phi = 0.3 (not a multiple of 1/8): P(m) =", np.round(p, 3), "-> peaks near 0.3 x 8 = 2.4")
