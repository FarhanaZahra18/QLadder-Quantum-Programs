"""L8-02 Phase-flip code (PennyLane). Same encoding, basis changes, syndrome and correction as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=5)
DATA = (0, 1, 2)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}


def basis_change():
    for q in DATA:
        qml.Hadamard(wires=q)                                     # |0>,|1> <-> |+>,|->  (Z errors <-> X errors)


def _encode_error_syndrome(theta, flipped):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    qml.CNOT(wires=[0, 2])
    basis_change()
    for q in flipped:
        qml.PauliZ(wires=q)
    basis_change()
    qml.CNOT(wires=[0, 3])
    qml.CNOT(wires=[1, 3])
    qml.CNOT(wires=[1, 4])
    qml.CNOT(wires=[2, 4])


@qml.qnode(dev)
def _syndrome_probs(theta, flipped):
    _encode_error_syndrome(theta, flipped)
    return qml.probs(wires=[3, 4])


@qml.qnode(dev)
def _full(theta, flipped):
    _encode_error_syndrome(theta, flipped)
    for s, target in TABLE.items():
        if target is not None:
            qml.MultiControlledX(wires=[3, 4, target], control_values=[int(s[0]), int(s[1])])
    basis_change()
    basis_change()                                                # back to the code basis, then decode
    qml.CNOT(wires=[0, 2])
    qml.CNOT(wires=[0, 1])
    qml.RY(-theta, wires=0)
    return qml.probs(wires=0)


def syndrome(theta, flipped) -> str:
    return format(int(np.argmax(_syndrome_probs(theta, list(flipped)))), "02b")


def success(theta, flipped) -> float:
    return float(_full(theta, list(flipped))[0])


if __name__ == "__main__":
    for err in (None, 0, 1, 2):
        f = [] if err is None else [err]
        print(f"Z on {err}: syndrome {syndrome(1.2, f)}, recovered " + ", ".join(f"{success(t, f):.3f}" for t in common.THETAS))
    print(f"p = 0.1: logical error {common.logical_error(success, 0.1):.5f} (model {common.logical_error_model(0.1):.5f})")
