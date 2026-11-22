"""L8-05 BUGGY (pennylane): majority_vote_off_by_one.

The decoder returns 1 when at least d//2 qubits read 1, instead of more than d//2. For |1_L> this is
even more forgiving, so its logical error looks better than the formula; for |0_L> a single flip at d = 3
already decodes as 1.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {d: qml.device("default.mixed", wires=d) for d in common.DISTANCES}


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2 - 1)                   # BUG: off by one, ties of d//2 ones go to 1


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
