"""BUGGY VARIANT of L2-11 (PennyLane).

Bug: traces out the wrong qubit. The code passes the qubit to REMOVE (Qiskit habit), but qml.density_matrix() expects the wires to KEEP.
Invisible on a Bell state (both halves look the same: I/2), caught on |+>|0>: you get |0><0| instead of |+><+|.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def reduced(state: str, keep: int) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        if state == "bell":
            qml.CNOT(wires=[0, 1])
        return qml.density_matrix(wires=[1 - keep])  # BUG: Qiskit habit, passes the qubit to remove

    return np.asarray(circuit())

