"""L4-06 BUGGY (pennylane): iterations_ignore_marked_count.

The iteration count uses sqrt(N) instead of sqrt(N/M), i.e. assumes M = 1.
With one marked item it is perfect; with M = 2 or 3 it does TOO MANY iterations and overshoots.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N_QUBITS = 3
dev = qml.device("default.qubit", wires=N_QUBITS)


def oracle(marked):
    for w in marked:
        zeros = [i for i, b in enumerate(w) if b == "0"]
        for i in zeros:
            qml.PauliX(wires=i)
        qml.CCZ(wires=[0, 1, 2])
        for i in zeros:
            qml.PauliX(wires=i)


def diffusion():
    for i in range(N_QUBITS):
        qml.Hadamard(wires=i)
        qml.PauliX(wires=i)
    qml.CCZ(wires=[0, 1, 2])
    for i in range(N_QUBITS):
        qml.PauliX(wires=i)
        qml.Hadamard(wires=i)


def optimal_iterations(n: int, m: int) -> int:
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(1 / 2 ** n)))))   # BUG: ignores m (assumes one marked item)


@qml.qnode(dev)
def _probs(marked, k):
    for i in range(N_QUBITS):
        qml.Hadamard(wires=i)
    for _ in range(k):
        oracle(marked)
        diffusion()
    return qml.probs(wires=range(N_QUBITS))


def p_success(marked, iterations: int | None = None) -> float:
    marked = list(marked)
    k = optimal_iterations(N_QUBITS, len(marked)) if iterations is None else iterations
    probs = _probs(marked, k)
    return float(sum(probs[int(w, 2)] for w in marked))
