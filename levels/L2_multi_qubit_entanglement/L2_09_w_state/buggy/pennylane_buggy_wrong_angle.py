"""BUGGY VARIANT of L2-09 (PennyLane).

Bug: wrong first angle, cos(theta/2) = sqrt(1/3) instead of sqrt(2/3) (the two are easy to mix up).
q0 = 1 now happens 2/3 of the time, so "100" shows up ~67% instead of ~33%.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA = 2 * np.arccos(np.sqrt(1 / 3))  # BUG: should be np.sqrt(2 / 3)


def _ops() -> None:
    qml.RY(THETA, wires=0)
    qml.PauliX(wires=0)
    qml.CRY(np.pi / 2, wires=[0, 1])
    qml.PauliX(wires=0)
    qml.PauliX(wires=2)
    qml.CNOT(wires=[0, 2])
    qml.CNOT(wires=[1, 2])


def statevector() -> np.ndarray:
    dev = qml.device("default.qubit", wires=3)

    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.state()

    return np.asarray(circuit())


def sample(shots: int = 3000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=3, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.counts(wires=[0, 1, 2])

    return {str(k): int(v) for k, v in circuit().items()}

