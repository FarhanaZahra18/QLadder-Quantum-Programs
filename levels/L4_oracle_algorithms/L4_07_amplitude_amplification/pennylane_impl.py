"""L4-07 Amplitude amplification (PennyLane). Same A, marking and reflection as qiskit_impl.py.
A-dagger is written with RY(-t); qml.adjoint(prepare)(angles) would work too.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_07_common", Path(__file__).parent / "common.py")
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
    unprepare(angles)
    for i in range(3):
        qml.PauliX(wires=i)
    qml.CCZ(wires=[0, 1, 2])
    for i in range(3):
        qml.PauliX(wires=i)
    prepare(angles)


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


if __name__ == "__main__":
    for angles, label in ((common.SKEWED, "skewed A"), (common.UNIFORM, "uniform A (= Grover)")):
        for good in common.GOOD_SETS:
            k_best = common.optimal_k(angles, good)
            ps = [round(p_good(angles, good, k), 3) for k in range(k_best + 2)]
            print(f"{label:20} good={good}: a = {common.a_good(angles, good):.4f}, best k = {k_best}, "
                  f"P(good) for k = 0..{k_best + 1}: {ps}")
