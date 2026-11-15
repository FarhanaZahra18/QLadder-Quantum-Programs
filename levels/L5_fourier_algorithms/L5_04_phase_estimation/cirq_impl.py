"""L5-04 Quantum phase estimation (Cirq). Same circuit as qiskit_impl.py.
Controlled-U: cirq.MatrixGate(U).controlled().on(control, target); inverse QFT: cirq.qft(..., inverse=True).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
Q = cirq.LineQubit.range(N + 1)
TGT = Q[N]


def build_circuit(U=common.T, psi: str = "1") -> cirq.Circuit:
    ops = []
    if psi in ("1", "-"):
        ops.append(cirq.X(TGT))
    if psi in ("+", "-"):
        ops.append(cirq.H(TGT))
    ops.append(cirq.H.on_each(*Q[:N]))
    cu = cirq.MatrixGate(np.asarray(U)).controlled()
    for j in range(N):
        power = 2 ** (N - 1 - j)
        for _ in range(power):
            ops.append(cu.on(Q[j], TGT))
    ops.append(cirq.qft(*Q[:N], inverse=True))
    return cirq.Circuit(ops)


def estimate_probs(U, psi: str) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(U, psi), qubit_order=Q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2 ** N, 2).sum(axis=1)      # sum out the target (last bit)


def estimate(U, psi: str) -> float:
    return int(np.argmax(estimate_probs(U, psi))) / 2 ** N


if __name__ == "__main__":
    print("U          | true phi | estimate | P(best) | P over m = 0..7")
    for name, U, psi, phi in common.CASES:
        p = estimate_probs(U, psi)
        print(f"{name:10} | {phi:.4f}   | {estimate(U, psi):.4f}   | {p.max():.3f}   | {np.round(p, 3)}")
    p = estimate_probs(common.T, "+")
    print("T with |+> (NOT an eigenstate):", np.round(p, 3), "-> 0 (from |0>, phi = 0) or 1 (from |1>, phi = 1/8)")
