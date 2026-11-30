"""L10-03 Circuit equivalence checking (PennyLane).

Unitaries from qml.matrix(..., wire_order=[0, 1, 2]) (q0-first), compared up to a global phase as in
qiskit_impl.py and cross-checked with qml.math.allclose after removing the phase.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ONE = {"h": qml.Hadamard, "x": qml.PauliX, "y": qml.PauliY, "z": qml.PauliZ, "t": qml.T, "s": qml.S}
ROT = {"rz": qml.RZ, "rx": qml.RX, "p": qml.PhaseShift}


def equivalent(u: np.ndarray, v: np.ndarray, atol=1e-9) -> bool:
    """True if v = e^(i a) u for some a."""
    return bool(abs(abs(np.trace(u.conj().T @ v)) - u.shape[0]) < atol)


def global_phase(u, v) -> float:
    return float(np.angle(np.trace(u.conj().T @ v)))


def _apply(ops):
    for op in ops:
        k = op[0]
        if k in ONE:
            ONE[k](wires=op[1])
        elif k == "tdg":
            qml.adjoint(qml.T(wires=op[1]))
        elif k in ROT:
            ROT[k](op[1], wires=op[2])
        elif k == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        elif k == "cz":
            qml.CZ(wires=[op[1], op[2]])
        elif k == "swap":
            qml.SWAP(wires=[op[1], op[2]])
        elif k == "ccx":
            qml.Toffoli(wires=list(op[1:]))
        elif k == "ccz":
            qml.CCZ(wires=list(op[1:]))
        elif k == "crz":
            qml.CRZ(op[1], wires=[op[2], op[3]])
        elif k == "cp":
            qml.ControlledPhaseShift(op[1], wires=[op[2], op[3]])
        else:
            raise KeyError(k)


def unitary(ops) -> np.ndarray:
    return np.asarray(qml.matrix(_apply, wire_order=list(range(common.N)))(ops))


def library_equiv(ops_a, ops_b) -> bool:
    u, v = unitary(ops_a), unitary(ops_b)
    phase = np.trace(u.conj().T @ v)
    return bool(abs(phase) > 1e-9 and qml.math.allclose(u * phase / abs(phase), v))


def check(name) -> bool:
    a, b, _, _ = common.PAIRS[name]
    return equivalent(unitary(a), unitary(b))


if __name__ == "__main__":
    for name, (a, b, eq, kind) in common.PAIRS.items():
        print(f"{name:<24} expected {eq!s:<5} ours {check(name)!s:<5} library {library_equiv(a, b)}")
