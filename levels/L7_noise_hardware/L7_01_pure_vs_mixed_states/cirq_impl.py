"""L7-01 Pure vs mixed states (Cirq). Same three constructions as qiskit_impl.py.
cirq.DensityMatrixSimulator gives rho; cirq.partial_trace traces out q1.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def pure(theta, phi) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.Z(Q[0]) ** (phi / np.pi)])
    return SIM.simulate(c, qubit_order=[Q[0]]).final_density_matrix


def mixture(p, a, b) -> np.ndarray:
    rho_a, rho_b = pure(*a), pure(*b)
    return p * rho_a + (1 - p) * rho_b


def reduced(theta) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1])])
    rho = SIM.simulate(c, qubit_order=Q).final_density_matrix
    return cirq.partial_trace(rho.reshape(2, 2, 2, 2), keep_indices=[0])     # keep q0


if __name__ == "__main__":
    print(cirq.Circuit([cirq.ry(np.pi / 3).on(Q[0]), cirq.CNOT(Q[0], Q[1])]))
    for th, ph in common.PURE_CASES:
        print(f"pure theta {th:.3f}: {common.summary(pure(th, ph))}")
    for p, a, b in common.MIXTURES:
        print(f"mixture p {p:.1f}: {common.summary(mixture(p, a, b))}")
    for th in common.REDUCED_THETAS:
        print(f"reduced theta {th:.3f}: {common.summary(reduced(th))}")
