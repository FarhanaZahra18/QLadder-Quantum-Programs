"""BUGGY VARIANT of L1-11 (PennyLane).

Bug: the test oracle compares statevectors with plain equality (np.allclose).
It says |+> and e^(i*pi/4)|+> are different states, but they are physically identical.
A "false alarm" oracle: it would fail correct quantum programs.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

STATES = ("plus", "plus_global", "plus_relative")


def state(kind: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        if kind == "plus_global":
            qml.GlobalPhase(-np.pi / 4)        # e^(-i*(-pi/4)) = e^(i*pi/4)
        elif kind == "plus_relative":
            qml.PhaseShift(np.pi / 2, wires=0)  # only the |1> part gets i
        return qml.state()

    return np.asarray(circuit())


def same_physical_state(a: np.ndarray, b: np.ndarray) -> bool:
    return bool(np.allclose(a, b, atol=1e-6))  # BUG: ignores that global phase is unobservable


