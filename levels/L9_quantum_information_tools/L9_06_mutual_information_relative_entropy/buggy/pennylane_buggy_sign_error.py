"""L9-06 BUGGY (pennylane): sign_error.

Mutual information is computed as S(A) + S(B) + S(AB) instead of S(A) + S(B) - S(AB). For pure global states
S(AB) = 0, so the result is still right; for every mixed state it is too large by 2 S(AB).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)


@qml.qnode(dev)
def _rho(name):
    for op in common.STATES[name]:
        if op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        elif op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        elif op[0] == "depol":
            qml.DepolarizingChannel(op[1], wires=op[2])
        else:
            qml.PhaseFlip(op[1], wires=op[2])
    return qml.density_matrix(wires=[0, 1])


def density_matrix(name) -> np.ndarray:
    return np.asarray(_rho(name))                                  # wire 0 is the leftmost bit


def reduced(name, keep: int) -> np.ndarray:
    return np.asarray(qml.math.reduce_dm(density_matrix(name), indices=[keep]))


def mutual_information(name) -> float:
    return common.entropy(reduced(name, 0)) + common.entropy(reduced(name, 1)) + common.entropy(density_matrix(name))  # BUG: + S(AB)


def library_mi(name) -> float:
    return float(qml.math.mutual_info(density_matrix(name), [0], [1], base=2))


def library_relative_entropy(rho, sigma) -> float:
    return float(qml.math.relative_entropy(rho, sigma, base=2))


def mi_as_relative_entropy(name) -> float:
    return common.relative_entropy(density_matrix(name), np.kron(reduced(name, 0), reduced(name, 1)))
