"""L3-07 BUGGY (pennylane): s_instead_of_sdg.

The imaginary-part circuit uses S instead of S-dagger, so Im<psi|U|psi> comes out
with the WRONG SIGN. Real part is untouched; Hermitian U (Z, X, Y: Im = 0) hides it.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(U, psi, imag):
    qml.RY(psi[0], wires=1)
    qml.PhaseShift(psi[1], wires=1)
    qml.Hadamard(wires=0)
    if imag:
        qml.S(wires=0)  # BUG: S instead of S-dagger; flips the sign of the imaginary part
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
