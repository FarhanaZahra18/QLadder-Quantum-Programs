"""L3-06 BUGGY (pennylane): wrong_matrix_ordering.

The matrix is placed on the qubits in the wrong order, so q0 and q1 swap roles.
Symmetric gates (iSWAP, SWAP, CZ) and 1-qubit gates hide it; controlled-V reveals it.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def add_custom(U, wires):
    U = common.require_unitary(U)
    qml.QubitUnitary(U, wires=list(reversed(list(wires))))  # BUG: wires reversed; PennyLane is qubit-0-first


def circuit_matrix(U):
    n = int(np.log2(len(U)))
    return qml.matrix(lambda: add_custom(U, range(n)), wire_order=list(range(n)))()


def probs(U, input_bits: str):
    n = int(np.log2(len(U)))

    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        for i, b in enumerate(input_bits):
            if b == "1":
                qml.PauliX(wires=i)
        add_custom(U, range(n))
        return qml.probs(wires=list(range(n)))
    return np.asarray(circuit())
