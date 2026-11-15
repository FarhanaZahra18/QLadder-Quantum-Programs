"""L2-12 No-cloning demo (PennyLane).

CNOT copies |0> and |1>, but turns |+>|0> into a Bell state instead of |+>|+>.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard], "+i": [qml.Hadamard, qml.S]}
STATES = list(PREP)


def _state(ops) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        ops()
        return qml.state()

    return np.asarray(circuit())


def clone_attempt(state: str) -> np.ndarray:
    def ops():
        for g in PREP[state]:
            g(wires=0)
        qml.CNOT(wires=[0, 1])  # the "copier"
    return _state(ops)


def perfect_copy(state: str) -> np.ndarray:
    def ops():
        for w in (0, 1):
            for g in PREP[state]:
                g(wires=w)
    return _state(ops)


def is_perfect_copy(state: str) -> bool:
    return common.fidelity(clone_attempt(state), perfect_copy(state)) > 1 - 1e-6


if __name__ == "__main__":
    for s in STATES:
        f = common.fidelity(clone_attempt(s), perfect_copy(s))
        print(f"copy |{s}>:  fidelity with |{s}>|{s}> = {f:.2f}  ->  {'copied' if is_perfect_copy(s) else 'FAILED'}")
