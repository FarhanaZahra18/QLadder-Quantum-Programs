"""L8-01 Bit-flip code (PennyLane). Same encoding, syndrome and correction table as qiskit_impl.py;
corrections with qml.MultiControlledX(control_values=...)."""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=5)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}                  # syndrome (q3, q4) -> data qubit to fix


def _prepare_and_syndrome(theta, flipped):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    qml.CNOT(wires=[0, 2])
    for q in flipped:
        qml.PauliX(wires=q)
    qml.CNOT(wires=[0, 3])
    qml.CNOT(wires=[1, 3])
    qml.CNOT(wires=[1, 4])
    qml.CNOT(wires=[2, 4])


@qml.qnode(dev)
def _syndrome_probs(theta, flipped):
    _prepare_and_syndrome(theta, flipped)
    return qml.probs(wires=[3, 4])


@qml.qnode(dev)
def _full(theta, flipped):
    _prepare_and_syndrome(theta, flipped)
    for s, target in TABLE.items():
        if target is not None:
            qml.MultiControlledX(wires=[3, 4, target], control_values=[int(s[0]), int(s[1])])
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
        print(f"error on {err}: syndrome {syndrome(1.2, f)}, recovered {success(1.2, f):.3f}")
    for p in (0.01, 0.1):
        print(f"p = {p}: logical error {common.logical_error(success, p):.5f} (model {common.logical_error_model(p):.5f})")
