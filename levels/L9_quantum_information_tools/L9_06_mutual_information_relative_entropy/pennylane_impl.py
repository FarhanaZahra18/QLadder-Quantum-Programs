"""L9-06 Mutual information and relative entropy (PennyLane).

default.mixed with qml.DepolarizingChannel / qml.PhaseFlip, reduced states with qml.math.reduce_dm, checked
against qml.math.mutual_info and qml.math.relative_entropy (both need base=2; the default is the natural log).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_06_common", Path(__file__).parent / "common.py")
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
    return common.entropy(reduced(name, 0)) + common.entropy(reduced(name, 1)) - common.entropy(density_matrix(name))


def library_mi(name) -> float:
    return float(qml.math.mutual_info(density_matrix(name), [0], [1], base=2))


def library_relative_entropy(rho, sigma) -> float:
    return float(qml.math.relative_entropy(rho, sigma, base=2))


def mi_as_relative_entropy(name) -> float:
    return common.relative_entropy(density_matrix(name), np.kron(reduced(name, 0), reduced(name, 1)))


if __name__ == "__main__":
    for name in common.STATES:
        print(f"{name:<14} I(A:B) {round(mutual_information(name), 4) + 0.0:.4f}   "
              f"classical {round(common.classical_mi(density_matrix(name)), 4) + 0.0:.4f}")
