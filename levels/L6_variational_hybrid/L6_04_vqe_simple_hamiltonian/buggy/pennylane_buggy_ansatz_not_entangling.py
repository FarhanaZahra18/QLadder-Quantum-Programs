"""L6-04 BUGGY (pennylane): ansatz_not_entangling.

The CNOT is missing, so the ansatz can only make product states and can never reach the entangled
singlet. VQE still runs smoothly: the energy falls, the optimiser converges, and the result obeys the
variational bound E >= E0. It just converges to -1 (the best product state) instead of -3.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = []                  # BUG: no entangling gate, so the ansatz only makes product states
dev = qml.device("default.qubit", wires=2)
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def ansatz(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    for c, tgt in ENTANGLERS:
        qml.CNOT(wires=[c, tgt])
    qml.RY(t[2], wires=0)
    qml.RY(t[3], wires=1)


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


def energy_fn(terms=common.HEISENBERG):
    H = qml.Hamiltonian([c for c, _ in terms], [_op(p) for _, p in terms])

    @qml.qnode(dev)
    def node(t):
        ansatz(t)
        return qml.expval(H)

    return lambda t: float(node(np.asarray(t)))


@qml.qnode(dev)
def _state(t):
    ansatz(t)
    return qml.state()


def state(t) -> np.ndarray:
    return np.asarray(_state(np.asarray(t)))


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))

