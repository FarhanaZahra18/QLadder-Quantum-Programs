"""L9-04 Classical shadows (PennyLane).

Same settings, outcome draws and estimator as qiskit_impl.py, with probabilities from qml.probs. The same data
also go through PennyLane's built-in qml.ClassicalShadow (recipes 0 = X, 1 = Y, 2 = Z, as here).
"""
import importlib.util
from functools import lru_cache, reduce
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_04_common", Path(__file__).parent / "common.py")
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
            qml.adjoint(qml.S(wires=q))
            qml.Hadamard(wires=q)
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


if __name__ == "__main__":
    for name in common.STATES:
        print(name + ":  " + "   ".join(f"{l} {shadow_estimate(name, l)[0]:+.3f} (exact {exact(name, l):+.3f})"
                                       for l in ("ZZI", "XXX", "YYX")))
