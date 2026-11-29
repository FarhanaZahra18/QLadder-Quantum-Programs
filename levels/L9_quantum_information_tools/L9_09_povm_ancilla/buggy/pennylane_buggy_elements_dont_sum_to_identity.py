"""L9-09 BUGGY (pennylane): elements_dont_sum_to_identity.

The SIC elements get weight 1/4 instead of 1/2, so they sum to I/2 and Tr(E_k rho) sums to 0.5. The Naimark
construction normalises V when it completes it to a unitary, so the circuit still gives the right outcome
probabilities: only checks on the elements themselves see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
GATES = {"x": qml.PauliX, "h": qml.Hadamard, "s": qml.S}


def povm(name: str) -> list:
    if name == "usd":
        c = 1 / (1 + common.OVERLAP)
        one, minus = np.diag([0, 1]), np.full((2, 2), 0.5) * np.array([[1, -1], [-1, 1]])
        e1, e2 = c * one, c * minus                                # "it was |+>", "it was |0>"
        return [e1, e2, np.eye(2) - e1 - e2]
    if name == "trine":
        return [2 / 3 * np.outer(t, t.conj()) for t in common.TRINE]
    if name == "sic":
        return [0.25 * np.outer(t, t.conj()) for t in common.TETRA]  # BUG: weight 1/4, elements sum to I/2
    raise KeyError(name)


def _prepare(inp):
    for op in common.INPUTS[inp]:
        if op[0] in GATES:
            GATES[op[0]](wires=0)
        elif op[0] == "ry":
            qml.RY(op[1], wires=0)
        else:
            qml.RZ(op[1], wires=0)


@qml.qnode(qml.device("default.qubit", wires=2))
def _probs(u, inp):
    _prepare(inp)
    qml.QubitUnitary(u, wires=[0, 1])
    return qml.probs(wires=[0, 1])


@qml.qnode(qml.device("default.mixed", wires=1))
def _rho(inp):
    _prepare(inp)
    return qml.density_matrix(wires=[0])


def outcome_probs(name, inp) -> np.ndarray:
    return np.asarray(_probs(common.naimark_unitary(povm(name)), inp))


def input_state(inp) -> np.ndarray:
    return np.asarray(_rho(inp))
