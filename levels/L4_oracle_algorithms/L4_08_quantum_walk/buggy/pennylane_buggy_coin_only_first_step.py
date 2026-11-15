"""L4-08 BUGGY (pennylane): coin_only_first_step.

The coin is tossed only on the first step; after that the walker just keeps going in both
directions (two spikes moving apart). After 1 step this is identical to the real walk.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
NP = common.N_POS
POS = list(range(1, NP + 1))
dev = qml.device("default.qubit", wires=NP + 1)


def _mcx(controls, target):
    qml.MultiControlledX(wires=controls + [target])


def shift():
    for j in range(NP):
        _mcx([0] + POS[j + 1:], POS[j])          # +1 when coin = 1
    qml.PauliX(wires=0)
    for j in reversed(range(NP)):
        _mcx([0] + POS[j + 1:], POS[j])          # -1 when coin = 0
    qml.PauliX(wires=0)


@qml.qnode(dev)
def _probs(steps):
    qml.PauliX(wires=POS[0])
    qml.Hadamard(wires=0)
    qml.S(wires=0)
    for _ in range(steps):
        if _ == 0: qml.Hadamard(wires=0)         # BUG: coin tossed only on the first step
        shift()
    return qml.probs(wires=POS)


def position_probs(steps: int) -> np.ndarray:
    return np.asarray(_probs(steps))
