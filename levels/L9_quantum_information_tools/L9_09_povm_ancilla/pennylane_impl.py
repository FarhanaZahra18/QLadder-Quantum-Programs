"""L9-09 POVM using an ancilla (PennyLane).

Same POVM elements and Naimark unitary as qiskit_impl.py, applied with qml.QubitUnitary on wires [0, 1]
(wire 0 is the high bit, so the q0-first matrix is used as it is).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent / "common.py")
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
        return [0.5 * np.outer(t, t.conj()) for t in common.TETRA]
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


if __name__ == "__main__":
    for name in ("usd", "trine", "sic"):
        ok = all(np.allclose(outcome_probs(name, i)[:len(povm(name))], common.born(povm(name), input_state(i)))
                 for i in common.INPUTS)
        print(f"{name}: sum = I {np.allclose(sum(povm(name)), np.eye(2))}, circuit = Tr(E rho) {ok}")
