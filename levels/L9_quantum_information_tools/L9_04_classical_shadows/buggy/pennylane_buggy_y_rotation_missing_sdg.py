"""L9-04 BUGGY (pennylane): y_rotation_missing_sdg.

The Y-basis rotation forgets S^dagger before H, so a qubit "measured in Y" is really measured in X. The
recipes still say Y, so every observable with a Y is estimated from X data.
"""
import importlib.util
from functools import lru_cache, reduce
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N_QUBITS)
PAULI = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def _prepare(name):
    for op in common.STATES[name]:
        if op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        elif op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        else:
            qml.RX(op[1], wires=op[2])


@qml.qnode(dev)
def _probs(name, setting):
    _prepare(name)
    for q, b in enumerate(setting):
        if b == "X":
            qml.Hadamard(wires=q)
        elif b == "Y":
            qml.Hadamard(wires=q)                                 # BUG: adjoint(S) missing, measures X
    return qml.probs(wires=range(common.N_QUBITS))


def _observable(label):
    return reduce(lambda a, b: a @ b, [PAULI[p](q) for q, p in enumerate(label) if p != "I"])


@qml.qnode(dev)
def _exact(name, label):
    _prepare(name)
    return qml.expval(_observable(label))


@lru_cache(maxsize=None)
def setting_probs(name) -> dict:
    return {s: np.asarray(_probs(name, s)) for s in common.SETTINGS}


def exact(name, label) -> float:
    return float(_exact(name, label))


@lru_cache(maxsize=None)
def shadow(name, n=common.SNAPSHOTS, seed=common.SEED):
    recipes, u = common.draw_settings(n, seed)
    return recipes, common.draw_outcomes(setting_probs(name), recipes, u)


def shadow_estimate(name, label, n=common.SNAPSHOTS, seed=common.SEED):
    return common.estimate(label, *shadow(name, n, seed))


def builtin_estimate(name, label, n=common.SNAPSHOTS, seed=common.SEED) -> float:
    recipes, bits = shadow(name, n, seed)
    return float(qml.ClassicalShadow(bits, recipes).expval(_observable(label)))
