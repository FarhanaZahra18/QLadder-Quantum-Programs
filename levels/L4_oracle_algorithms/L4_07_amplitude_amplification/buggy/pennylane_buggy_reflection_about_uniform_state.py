"""L4-07 BUGGY (pennylane): reflection_about_uniform_state.

The diffusion is copied from Grover: it reflects about the UNIFORM state (H layers)
instead of about A|0>. When A happens to make the uniform state, this is exactly right,
so tests that only use uniform A pass.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=3)


def prepare(angles):
    for i, t in enumerate(angles):
        qml.RY(t, wires=i)


def unprepare(angles):
    for i, t in enumerate(angles):
        qml.RY(-t, wires=i)


def mark(good):
    for w in good:
        zeros = [i for i, b in enumerate(w) if b == "0"]
        for i in zeros:
            qml.PauliX(wires=i)
        qml.CCZ(wires=[0, 1, 2])
        for i in zeros:
            qml.PauliX(wires=i)


def reflect_about_start(angles):
    for i in range(3):
        qml.Hadamard(wires=i)               # BUG: Grover's H instead of A-dagger
    for i in range(3):
        qml.PauliX(wires=i)
    qml.CCZ(wires=[0, 1, 2])
    for i in range(3):
        qml.PauliX(wires=i)
    for i in range(3):
        qml.Hadamard(wires=i)               # BUG: Grover's H instead of A


@qml.qnode(dev)
def _probs(angles, good, k):
    prepare(angles)
    for _ in range(k):
        mark(good)
        reflect_about_start(angles)
    return qml.probs(wires=[0, 1, 2])


def p_good(angles, good, k: int) -> float:
    probs = _probs(list(angles), list(good), k)
    return float(sum(probs[int(w, 2)] for w in good))
