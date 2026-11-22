"""L8-05 Repetition code: distance and threshold (Qiskit).

Density-matrix simulation: encode |0_L> or |1_L> on d qubits, bit-flip noise on every qubit, then the exact
outcome distribution is decoded by majority vote.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2)                       # majority vote


def encode(d: int, logical: int) -> QuantumCircuit:
    qc = QuantumCircuit(d)
    if logical:
        qc.x(0)
    for q in range(1, d):
        qc.cx(0, q)
    return qc


def build_circuit() -> QuantumCircuit:
    return encode(5, 1)


def noisy_distribution(d: int, p: float, logical: int) -> np.ndarray:
    flip = Kraus([np.sqrt(1 - p) * np.eye(2), np.sqrt(p) * np.array([[0, 1], [1, 0]])])
    rho = DensityMatrix(encode(d, logical))
    for q in range(d):
        rho = rho.evolve(flip, [q])
    return rho.reverse_qargs().probabilities()                    # q0-first


def logical_error(d: int, p: float, logical: int = 0) -> float:
    return common.logical_error_from_distribution(noisy_distribution(d, p, logical), d, logical, decode)


if __name__ == "__main__":
    print(build_circuit().draw())
    print("p      | " + " | ".join(f"d = {d} (sim / formula)" for d in common.DISTANCES))
    for p in common.PS:
        print(f"{p:<6} | " + " | ".join(f"{logical_error(d, p):.5f} / {common.logical_error_model(d, p):.5f}"
                                        for d in common.DISTANCES))
    print("threshold: every distance gives 0.5 at p = 0.5; below it longer codes win, above it they lose")
    for p in (0.01, 0.1):
        print(f"overhead: p = {p}, target logical error 1e-6 -> distance {common.distance_needed(p, 1e-6)}")
