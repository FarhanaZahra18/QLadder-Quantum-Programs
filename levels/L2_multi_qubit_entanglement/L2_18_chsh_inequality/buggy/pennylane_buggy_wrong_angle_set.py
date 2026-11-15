"""BUGGY VARIANT of L2-18 (PennyLane).

Bug: wrong angle set: Bob's second angle has the wrong sign (-pi/4 instead of 3pi/4).
The four terms cancel and S = 0: the "test" finds no violation even though the state is maximally entangled.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(a: float, b: float) -> None:
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
    qml.RY(-a, wires=0)
    qml.RY(-b, wires=1)


def correlation(a: float, b: float) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops(a, b)
        return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))

    return float(circuit())


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(a, b)
        return qml.sample(wires=[0, 1])

    s = np.asarray(circuit()).reshape(shots, 2)
    return float(np.mean(np.where(s[:, 0] == s[:, 1], 1, -1)))


BAD_ANGLES = {**common.OPTIMAL, "b2": -common.np.pi / 4}  # BUG: should be 3pi/4


def S(angles: dict = BAD_ANGLES, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)

