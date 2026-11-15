"""L6-08 BUGGY (pennylane): missing_overlap_penalty.

The overlap penalty is dropped, so every "excited" level is just VQE again from a different start.
The results are still real eigenvalues of H, and still >= E0, so those checks pass. But each level
falls back to the ground state (overlap about 1 with level 0).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
_OPS = {"X": qml.PauliX, "Z": qml.PauliZ}


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


H = qml.Hamiltonian([c for c, _ in common.TERMS], [_op(p) for _, p in common.TERMS])
HMAT = qml.matrix(H, wire_order=[0, 1])


@qml.qnode(qml.device("default.qubit", wires=2))
def _state(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    for layer in range(common.LAYERS):
        qml.CNOT(wires=[0, 1])
        qml.RY(t[2 + 2 * layer], wires=0)
        qml.RY(t[3 + 2 * layer], wires=1)
    return qml.state()


def state(t) -> np.ndarray:
    return np.asarray(_state(np.asarray(t)))


def energy(t) -> float:
    s = state(t)
    return float(np.real(np.vdot(s, HMAT @ s)))


def penalty(s, previous) -> float:
    return 0.0                       # BUG: overlap penalty left out, so every level is plain VQE


def cost(t, previous) -> float:
    s = state(t)
    return float(np.real(np.vdot(s, HMAT @ s))) + penalty(s, previous)


def run_vqd(levels: int = 3):
    energies, states = [], []
    for k in range(levels):
        t = common.minimise(lambda x: cost(x, states), common.STARTS[k])
        energies.append(energy(t))
        states.append(state(t))
    return energies, states

