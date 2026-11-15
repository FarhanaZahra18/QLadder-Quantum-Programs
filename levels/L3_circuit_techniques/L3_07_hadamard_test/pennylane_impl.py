"""L3-07 Hadamard test (PennyLane). q0 ancilla, q1 system.
Controlled-U: qml.ControlledQubitUnitary(U, wires=[control, target]). S-dagger: qml.adjoint(qml.S).
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(U, psi, imag):
    qml.RY(psi[0], wires=1)
    qml.PhaseShift(psi[1], wires=1)
    qml.Hadamard(wires=0)
    if imag:
        qml.adjoint(qml.S)(wires=0)
    qml.ControlledQubitUnitary(U, wires=[0, 1])
    qml.Hadamard(wires=0)


def _p0(U, psi, imag, shots=None, seed=None):
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def circuit():
        _ops(U, psi, imag)
        return qml.probs(wires=0)
    return float(circuit()[0])


def expectation(U, psi=common.PSI) -> complex:
    return complex(2 * _p0(U, psi, False) - 1, 2 * _p0(U, psi, True) - 1)


def estimate(U, psi=common.PSI, shots: int = 4000, seed: int = 42) -> complex:
    return complex(2 * _p0(U, psi, False, shots, seed) - 1, 2 * _p0(U, psi, True, shots, seed) - 1)


if __name__ == "__main__":
    print("U        | expected <psi|U|psi> | Hadamard test (exact) | estimate (4000 shots)")
    for name, U in common.UNITARIES.items():
        e, h, s = common.expected(U), expectation(U), estimate(U)
        print(f"{name:8} | {e.real:+.3f} {e.imag:+.3f}i       | {h.real:+.3f} {h.imag:+.3f}i        | {s.real:+.3f} {s.imag:+.3f}i")
