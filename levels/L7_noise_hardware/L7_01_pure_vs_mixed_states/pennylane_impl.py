"""L7-01 Pure vs mixed states (PennyLane). Same three constructions as qiskit_impl.py.
qml.density_matrix(wires=...) returns the reduced density matrix of the chosen wires directly.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent / "common.py")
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
    return p * rho_a + (1 - p) * rho_b


def reduced(theta) -> np.ndarray:
    return np.asarray(_reduced(theta))


if __name__ == "__main__":
    print(qml.draw(_reduced)(np.pi / 3))
    for th, ph in common.PURE_CASES:
        print(f"pure theta {th:.3f}: {common.summary(pure(th, ph))}")
    for p, a, b in common.MIXTURES:
        print(f"mixture p {p:.1f}: {common.summary(mixture(p, a, b))}")
    for th in common.REDUCED_THETAS:
        print(f"reduced theta {th:.3f}: {common.summary(reduced(th))}")
