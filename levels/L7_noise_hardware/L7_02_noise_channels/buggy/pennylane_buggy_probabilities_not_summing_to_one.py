"""L7-02 BUGGY (pennylane): probabilities_not_summing_to_one.

The depolarising channel gives each of X, Y, Z probability p instead of p/3, so the Kraus probabilities
add up to 1 + 2p and Tr(rho) grows to 1 + 2p. The Bloch vector still points the same way, p = 0 is
unaffected, and bit flip and phase flip are correct.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)
BUILTIN = {"bit_flip": qml.BitFlip, "phase_flip": qml.PhaseFlip, "depolarising": qml.DepolarizingChannel}


def kraus(name: str, p: float):
    if name == "bit_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.X]
    if name == "phase_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.Z]
    q = np.sqrt(p)                          # BUG: each Pauli gets probability p, not p/3 (total 1 + 2p)
    return [np.sqrt(1 - p) * common.I2, q * common.X, q * common.Y, q * common.Z]


@qml.qnode(dev)
def _apply(rho, kraus_ops):
    qml.QubitDensityMatrix(rho, wires=0)
    qml.QubitChannel(kraus_ops, wires=0)
    return qml.density_matrix(wires=0)


@qml.qnode(dev)
def _builtin(rho, name, p):
    qml.QubitDensityMatrix(rho, wires=0)
    BUILTIN[name](p, wires=0)
    return qml.density_matrix(wires=0)


def apply(name: str, p: float, rho) -> np.ndarray:
    return np.asarray(_apply(rho, kraus(name, p)))


def builtin(name: str, p: float, rho) -> np.ndarray:
    return np.asarray(_builtin(rho, name, p))


def error_rate(p: float) -> float:
    return float(np.real(apply("bit_flip", p, common.STATES["|0>"])[1, 1]))

