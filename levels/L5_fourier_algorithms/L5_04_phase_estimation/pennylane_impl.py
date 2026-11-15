"""L5-04 Quantum phase estimation (PennyLane). Same circuit as qiskit_impl.py.
Controlled-U: qml.ControlledQubitUnitary(U, wires=[control, target]); inverse QFT: qml.adjoint(qml.QFT).
(PennyLane also has a built-in qml.QuantumPhaseEstimation template.)
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent / "common.py")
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
        power = 2 ** (N - 1 - j)
        for _ in range(power):
            qml.ControlledQubitUnitary(U, wires=[j, TGT])
    qml.adjoint(qml.QFT)(wires=range(N))
    return qml.probs(wires=range(N))


def estimate_probs(U, psi: str) -> np.ndarray:
    return np.asarray(_qpe(U, psi))


def estimate(U, psi: str) -> float:
    return int(np.argmax(estimate_probs(U, psi))) / 2 ** N


if __name__ == "__main__":
    print("U          | true phi | estimate | P(best) | P over m = 0..7")
    for name, U, psi, phi in common.CASES:
        p = estimate_probs(U, psi)
        print(f"{name:10} | {phi:.4f}   | {estimate(U, psi):.4f}   | {p.max():.3f}   | {np.round(p, 3)}")
    p = estimate_probs(common.T, "+")
    print("T with |+> (NOT an eigenstate):", np.round(p, 3), "-> 0 (from |0>, phi = 0) or 1 (from |1>, phi = 1/8)")
