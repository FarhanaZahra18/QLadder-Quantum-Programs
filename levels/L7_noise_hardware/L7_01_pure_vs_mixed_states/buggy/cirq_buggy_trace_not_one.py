"""L7-01 BUGGY (cirq): trace_not_one.

The mixture uses the weight p for both states, so Tr(rho) = 2p instead of 1. With p = 0.5, the case
most people try first, the two are identical. Pure and reduced states are not affected.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def pure(theta, phi) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.Z(Q[0]) ** (phi / np.pi)])
    return SIM.simulate(c, qubit_order=[Q[0]]).final_density_matrix


def mixture(p, a, b) -> np.ndarray:
    rho_a, rho_b = pure(*a), pure(*b)
    return p * rho_a + p * rho_b            # BUG: second weight should be (1 - p), so Tr(rho) = 2p


def reduced(theta) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1])])
    rho = SIM.simulate(c, qubit_order=Q).final_density_matrix
    return cirq.partial_trace(rho.reshape(2, 2, 2, 2), keep_indices=[0])     # keep q0

