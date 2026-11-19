"""L7-01 BUGGY (pennylane): trace_not_one.

The mixture uses the weight p for both states, so Tr(rho) = 2p instead of 1. With p = 0.5, the case
most people try first, the two are identical. Pure and reduced states are not affected.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


@qml.qnode(qml.device("default.qubit", wires=1))
def _pure(theta, phi):
    qml.RY(theta, wires=0)
    qml.PhaseShift(phi, wires=0)
    return qml.density_matrix(wires=[0])


@qml.qnode(qml.device("default.qubit", wires=2))
def _reduced(theta):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    return qml.density_matrix(wires=[0])                 # q1 traced out


def pure(theta, phi) -> np.ndarray:
    return np.asarray(_pure(theta, phi))


def mixture(p, a, b) -> np.ndarray:
    rho_a, rho_b = pure(*a), pure(*b)
    return p * rho_a + p * rho_b            # BUG: second weight should be (1 - p), so Tr(rho) = 2p


def reduced(theta) -> np.ndarray:
    return np.asarray(_reduced(theta))

