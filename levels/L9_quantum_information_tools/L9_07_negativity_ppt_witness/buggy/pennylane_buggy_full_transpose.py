"""L9-07 BUGGY (pennylane): full_transpose.

The "partial" transpose swaps the indices of both qubits, which is the full transpose. It has the same
eigenvalues as rho, so it is never negative: every state looks PPT and every negativity is 0.
The witness does not use the transpose and still works.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)
GATES = {"x": qml.PauliX, "z": qml.PauliZ, "h": qml.Hadamard}


def _prepare(name):
    for op in common.STATES[name]:
        if op[0] in GATES:
            GATES[op[0]](wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        elif op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        else:
            qml.DepolarizingChannel(op[1], wires=op[2])


@qml.qnode(dev)
def _rho(name):
    _prepare(name)
    return qml.density_matrix(wires=[0, 1])


@qml.qnode(dev)
def _correlators(name):
    _prepare(name)
    return [qml.expval(P(0) @ P(1)) for P in (qml.PauliX, qml.PauliY, qml.PauliZ)]


def density_matrix(name) -> np.ndarray:
    return np.asarray(_rho(name))                                  # wire 0 is the leftmost bit


def partial_transpose(rho: np.ndarray) -> np.ndarray:
    """Transpose qubit B only: rho[a b, a' b'] -> rho[a b', a' b]."""
    return rho.reshape(2, 2, 2, 2).transpose(2, 3, 0, 1).reshape(4, 4)   # BUG: transposes both qubits


def negativity(name) -> float:
    return common.negativity_from_eigenvalues(np.linalg.eigvalsh(partial_transpose(density_matrix(name))))


def is_ppt(name) -> bool:
    return bool(np.linalg.eigvalsh(partial_transpose(density_matrix(name))).min() > -1e-12)


def witness(name) -> float:
    return common.witness_from_correlators(*(float(v) for v in _correlators(name)))
