"""L5-02 BUGGY (cirq): angles_not_negated.

The gates are reversed correctly but the controlled-phase angles keep their + sign.
Phase readout then returns -m mod 8 instead of m, EXCEPT for phi = 0 and phi = 1/2,
where e^(i theta) = +-1 and the sign of the angle cannot matter.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent.parent / "common.py")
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
            ops.append(cirq.CZPowGate(exponent=2 / 2 ** (k - j + 1))(q[k], q[j]))    # BUG: angle not negated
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
