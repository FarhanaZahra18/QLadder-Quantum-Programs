"""L8-03 Shor's 9-qubit code (PennyLane). Same encoders, decoders (Toffoli majority votes) and order as
qiskit_impl.py; probabilities from qml.probs."""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)
ORDER = ("outer", "inner")                                       # encode outer (phase) code first, then inner (bit)


def outer_encode():
    qml.CNOT(wires=[0, 3])
    qml.CNOT(wires=[0, 6])
    for b in common.BLOCKS:
        qml.Hadamard(wires=b)


def inner_encode():
    for b in common.BLOCKS:
        qml.CNOT(wires=[b, b + 1])
        qml.CNOT(wires=[b, b + 2])


def inner_decode():
    for b in common.BLOCKS:                                       # majority vote inside each block fixes an X
        qml.CNOT(wires=[b, b + 1])
        qml.CNOT(wires=[b, b + 2])
        qml.Toffoli(wires=[b + 1, b + 2, b])


def outer_decode():
    for b in common.BLOCKS:                                       # majority vote over the blocks fixes a Z
        qml.Hadamard(wires=b)
    qml.CNOT(wires=[0, 3])
    qml.CNOT(wires=[0, 6])
    qml.Toffoli(wires=[3, 6, 0])


ENCODERS = {"outer": outer_encode, "inner": inner_encode}
DECODERS = {"outer": outer_decode, "inner": inner_decode}
PAULI = {"x": qml.PauliX, "y": qml.PauliY, "z": qml.PauliZ}


def _error(kind, qubit):
    if kind == "u":
        qml.QubitUnitary(common.u3(*common.RANDOM_U), wires=qubit)
    elif kind is not None:
        PAULI[kind](wires=qubit)


@qml.qnode(dev)
def _run(theta, errors):
    qml.RY(theta, wires=0)
    for name in ORDER:
        ENCODERS[name]()
    for kind, qubit in errors:
        _error(kind, qubit)
    for name in reversed(ORDER):                                  # undo in the opposite order
        DECODERS[name]()
    qml.RY(-theta, wires=0)
    return qml.probs(wires=0)


def success(theta, kind=None, qubit=0) -> float:
    return float(_run(theta, [(kind, qubit)])[0])


def two_errors(theta, first, second) -> float:
    return float(_run(theta, [first, second])[0])


if __name__ == "__main__":
    for kind in common.ERRORS + ("u",):
        worst = min(success(t, kind, q) for t in common.THETAS for q in range(common.N))
        print(f"error {kind} on any qubit, any state: worst recovery {worst:.6f}")
