"""L5-01 Quantum Fourier Transform (Cirq).
Hand-built with cirq.H, controlled phase (cirq.CZPowGate) and cirq.SWAP; built-in cirq.qft(*qubits)
is already qubit-0-first, so it needs no reversing. Simulated in complex128.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS
Q = cirq.LineQubit.range(N)


def qft_ops(q=Q):
    n = len(q)
    ops = []
    for j in range(n):
        ops.append(cirq.H(q[j]))
        for k in range(j + 1, n):
            ops.append(cirq.CZPowGate(exponent=2 / 2 ** (k - j + 1))(q[k], q[j]))   # phase 2 pi / 2^m
    for i in range(n // 2):
        ops.append(cirq.SWAP(q[i], q[n - 1 - i]))
    return ops


def build_circuit() -> cirq.Circuit:
    return cirq.Circuit(qft_ops())


def qft_matrix() -> np.ndarray:
    return build_circuit().unitary(qubit_order=Q)


def builtin_matrix() -> np.ndarray:
    return cirq.Circuit(cirq.qft(*Q)).unitary(qubit_order=Q)


def qft_probs(input_state) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(
        build_circuit(), qubit_order=Q, initial_state=np.asarray(input_state, dtype=np.complex128)).final_state_vector
    return np.abs(sv) ** 2


if __name__ == "__main__":
    print(build_circuit())
    print("hand-built QFT == DFT matrix:", np.allclose(qft_matrix(), common.dft()))
    print("built-in cirq.qft == DFT:", np.allclose(builtin_matrix(), common.dft()))
    print("QFT|000>: probabilities", np.round(qft_probs(np.eye(8)[0]), 3), "(uniform)")
    print("QFT|101>: amplitudes   ", np.round(qft_matrix()[:, 5], 3))
    for r in (2, 4):
        p = qft_probs(common.periodic_state(r))
        print(f"period r = {r}: peaks at {[k for k in range(8) if p[k] > 1e-9]}  (multiples of N/r = {8 // r})")
