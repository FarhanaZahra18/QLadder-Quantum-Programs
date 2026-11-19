"""L7-01 Pure vs mixed states (Qiskit).

Build one-qubit density matrices three ways (pure state, classical mixture, half of an entangled pair)
and compare trace, purity Tr(rho^2), Bloch-vector length and von Neumann entropy.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, partial_trace

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prep(theta, phi) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.ry(theta, 0)
    qc.p(phi, 0)
    return qc


def build_circuit():
    qc = QuantumCircuit(2)
    qc.ry(np.pi / 3, 0)
    qc.cx(0, 1)
    return qc


def pure(theta, phi) -> np.ndarray:
    return DensityMatrix.from_instruction(prep(theta, phi)).data


def mixture(p, a, b) -> np.ndarray:
    rho_a, rho_b = pure(*a), pure(*b)
    return p * rho_a + (1 - p) * rho_b


def reduced(theta) -> np.ndarray:
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.cx(0, 1)
    return partial_trace(DensityMatrix.from_instruction(qc), [1]).data       # trace out q1, keep q0


if __name__ == "__main__":
    print(build_circuit().draw())
    print("pure states RY(theta) P(phi)|0>:")
    for th, ph in common.PURE_CASES:
        print(f"  theta {th:.3f}, phi {ph:+.2f}: {common.summary(pure(th, ph))}")
    print("mixtures p|a><a| + (1-p)|b><b|:")
    for p, a, b in common.MIXTURES:
        print(f"  p {p:.1f}, a {tuple(round(x, 2) for x in a)}, b {tuple(round(x, 2) for x in b)}: "
              f"{common.summary(mixture(p, a, b))}")
    print("q0 of RY(theta) q0, CNOT (q1 traced out):")
    for th in common.REDUCED_THETAS:
        print(f"  theta {th:.3f}: {common.summary(reduced(th))}")
    print("rho for |0>,|1> 50/50:\n", np.round(mixture(0.5, (0.0, 0.0), (np.pi, 0.0)), 3))
