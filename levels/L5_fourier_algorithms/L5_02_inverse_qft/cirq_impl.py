"""L5-02 Inverse QFT (Cirq). Hand-built (reverse order, negated angles);
the built-in equivalent is cirq.qft(*qubits, inverse=True). Simulated in complex128.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent / "common.py")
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
            ops.append(cirq.CZPowGate(exponent=2 / 2 ** (k - j + 1))(q[k], q[j]))
    ops += [cirq.SWAP(q[i], q[n - 1 - i]) for i in range(n // 2)]
    return ops


def inverse_qft_ops(q=Q):
    n = len(q)
    ops = [cirq.SWAP(q[i], q[n - 1 - i]) for i in range(n // 2)]
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            ops.append(cirq.CZPowGate(exponent=-2 / 2 ** (k - j + 1))(q[k], q[j]))   # negated angle
        ops.append(cirq.H(q[j]))
    return ops


def build_circuit() -> cirq.Circuit:
    return cirq.Circuit(inverse_qft_ops())


def iqft_matrix() -> np.ndarray:
    return build_circuit().unitary(qubit_order=Q)


def builtin_iqft_matrix() -> np.ndarray:
    return cirq.Circuit(cirq.qft(*Q, inverse=True)).unitary(qubit_order=Q)


def roundtrip_matrix() -> np.ndarray:
    return cirq.Circuit(qft_ops() + inverse_qft_ops()).unitary(qubit_order=Q)


def readout_probs(phi: float) -> np.ndarray:
    prep = []
    for j, a in enumerate(common.phase_angles(phi)):
        prep += [cirq.H(Q[j]), cirq.ZPowGate(exponent=a / np.pi)(Q[j])]
    c = cirq.Circuit(prep + inverse_qft_ops())
    sv = cirq.Simulator(dtype=np.complex128).simulate(c, qubit_order=Q).final_state_vector
    return np.abs(sv) ** 2


if __name__ == "__main__":
    print(build_circuit())
    print("QFT-dagger == DFT-dagger:", np.allclose(iqft_matrix(), common.dft().conj().T))
    print("QFT then QFT-dagger == identity:", np.allclose(roundtrip_matrix(), np.eye(8)))
    print("phase readout, phi = m/8 (exact):")
    for m in range(8):
        p = readout_probs(m / 8)
        print(f"   phi = {m}/8 -> measured {int(np.argmax(p))} with P = {p.max():.3f}")
    p = readout_probs(0.3)
    print("phi = 0.3 (not a multiple of 1/8): P(m) =", np.round(p, 3), "-> peaks near 0.3 x 8 = 2.4")
