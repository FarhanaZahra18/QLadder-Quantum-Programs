"""BUGGY VARIANT of L2-12 (PennyLane).

Bug: the copy CHECK only compares Z-basis measurement probabilities of each qubit.
For |+>, the original is 50/50 and both "copies" are 50/50, so it wrongly reports "copied!".
A test oracle that looks at too little evidence "proves" something impossible.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).parent.parent / "common.py")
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
    # BUG: only compares per-qubit Z probabilities, should compare full states (fidelity)
    return np.allclose(common.z_marginals(clone_attempt(state)), common.z_marginals(perfect_copy(state)), atol=1e-6)

