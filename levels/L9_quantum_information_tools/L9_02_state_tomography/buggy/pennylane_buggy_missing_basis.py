"""L9-02 BUGGY (pennylane): missing_basis.

Only X and Z settings are measured (4 instead of 9), so every Pauli expectation with a Y is taken as 0.
For states with real amplitudes and no Y correlations this changes nothing.
"""
import importlib.util
from itertools import product
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BASES = ("X", "Z")                                                # BUG: the Y basis is never measured
dev = qml.device("default.mixed", wires=2)


def _prepare(name):
    for op in common.STATES[name]:
        if op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        elif op[0] == "rx":
            qml.RX(op[1], wires=op[2])
        elif op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            qml.DepolarizingChannel(op[1], wires=op[2])


@qml.qnode(dev)
def _rho(name):
    _prepare(name)
    return qml.density_matrix(wires=[0, 1])


@qml.qnode(dev)
def _probs(name, setting):
    _prepare(name)
    for q, b in enumerate(setting):
        if b == "X":
            qml.Hadamard(wires=q)
        elif b == "Y":
            qml.adjoint(qml.S(wires=q))
            qml.Hadamard(wires=q)
    return qml.probs(wires=[0, 1])


def true_state(name: str) -> np.ndarray:
    return np.asarray(_rho(name))


def setting_probs(name: str) -> dict:
    return {s: np.asarray(_probs(name, s)) for s in product(BASES, repeat=2)}


def tomography(name: str, shots=None, seed=common.SEED) -> np.ndarray:
    probs = setting_probs(name)
    if shots:
        rng = np.random.default_rng(seed)
        probs = {s: common.sample(p, shots, rng) for s, p in probs.items()}
    exp = {}
    for label in map("".join, product(common.PAULI_LABELS, repeat=2)):
        s = common.setting_for(label)
        exp[label] = common.expectation(probs[s], label) if s in probs else 0.0   # unmeasured: unknown -> 0
    return common.reconstruct(exp)
