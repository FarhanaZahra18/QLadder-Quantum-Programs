"""L8-05 Repetition code: distance and threshold (PennyLane).

Same encoder and majority-vote decoder as qiskit_impl.py; noise is qml.BitFlip on default.mixed, and
qml.probs gives the exact outcome distribution.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {d: qml.device("default.mixed", wires=d) for d in common.DISTANCES}


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2)                       # majority vote


def encode(d: int, logical: int):
    if logical:
        qml.PauliX(wires=0)
    for q in range(1, d):
        qml.CNOT(wires=[0, q])


def _qnode(d):
    @qml.qnode(DEVS[d])
    def circuit(p, logical):
        encode(d, logical)
        for q in range(d):
            qml.BitFlip(p, wires=q)
        return qml.probs(wires=range(d))
    return circuit


CIRCUITS = {d: _qnode(d) for d in common.DISTANCES}


def noisy_distribution(d: int, p: float, logical: int) -> np.ndarray:
    return np.asarray(CIRCUITS[d](p, logical))                    # wire 0 is the leftmost bit


def logical_error(d: int, p: float, logical: int = 0) -> float:
    return common.logical_error_from_distribution(noisy_distribution(d, p, logical), d, logical, decode)


if __name__ == "__main__":
    print("p      | " + " | ".join(f"d = {d}" for d in common.DISTANCES))
    for p in common.PS:
        print(f"{p:<6} | " + " | ".join(f"{logical_error(d, p):.5f}" for d in common.DISTANCES))
