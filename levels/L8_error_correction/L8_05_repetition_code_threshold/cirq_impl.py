"""L8-05 Repetition code: distance and threshold (Cirq).

Same encoder and majority-vote decoder as qiskit_impl.py; noise is cirq.bit_flip on every qubit, simulated
with cirq.DensityMatrixSimulator; the outcome distribution is the diagonal of the final density matrix.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2)                       # majority vote


def encode(d: int, logical: int) -> cirq.Circuit:
    q = cirq.LineQubit.range(d)
    c = cirq.Circuit()
    if logical:
        c.append(cirq.X(q[0]))
    c.append(cirq.CNOT(q[0], q[k]) for k in range(1, d))
    return c


def noisy_distribution(d: int, p: float, logical: int) -> np.ndarray:
    q = cirq.LineQubit.range(d)
    c = encode(d, logical) + cirq.Circuit(cirq.bit_flip(p).on_each(*q))
    rho = SIM.simulate(c, qubit_order=q).final_density_matrix
    return np.real(np.diag(rho))                                  # q0 is the leftmost bit


def logical_error(d: int, p: float, logical: int = 0) -> float:
    return common.logical_error_from_distribution(noisy_distribution(d, p, logical), d, logical, decode)


if __name__ == "__main__":
    print("p      | " + " | ".join(f"d = {d}" for d in common.DISTANCES))
    for p in common.PS:
        print(f"{p:<6} | " + " | ".join(f"{logical_error(d, p):.5f}" for d in common.DISTANCES))
