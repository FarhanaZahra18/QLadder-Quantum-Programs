"""L9-01 BUGGY (pennylane): fidelity_without_sqrt.

The fidelity drops the inner square root (and the square), so it returns Tr(sqrt(rho) sigma sqrt(rho)) =
Tr(rho sigma). That equals the true fidelity whenever one of the two states is pure, so pure-state tests pass.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)


@qml.qnode(dev)
def _state(name):
    for op in common.STATES[name]:
        if op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        elif op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            qml.DepolarizingChannel(op[1], wires=op[2])
    return qml.density_matrix(wires=[0, 1])


def density_matrix(name: str) -> np.ndarray:
    return np.asarray(_state(name))                                # wire 0 is the leftmost bit


def fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    s = common.psd_sqrt(rho)
    return float(np.real(np.trace(s @ sigma @ s)))                 # BUG: no inner sqrt, no square = Tr(rho sigma)


def library_fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(qml.math.fidelity(rho, sigma))


def library_trace_distance(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(qml.math.trace_distance(rho, sigma))


def compare(a: str, b: str):
    rho, sigma = density_matrix(a), density_matrix(b)
    return fidelity(rho, sigma), common.trace_distance(rho, sigma)
