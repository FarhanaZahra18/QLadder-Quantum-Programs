"""L3-09 BUGGY (cirq): last_feature_dropped.

Angle encoding skips the last feature (off-by-one), so that qubit stays |0>.
Data whose last value is 0 hides the bug. Basis and amplitude encoding are correct.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _sv(circuit, n):
    q = cirq.LineQubit.range(n)
    circuit = circuit + cirq.Circuit(cirq.I.on_each(*q))
    return cirq.Simulator(dtype=np.complex128).simulate(circuit, qubit_order=q).final_state_vector   # default is complex64


def basis_circuit(bits: str) -> cirq.Circuit:
    q = cirq.LineQubit.range(len(bits))
    return cirq.Circuit(cirq.X(q[i]) for i, b in enumerate(bits) if b == "1")


def angle_circuit(x, x_max: float = 1.0) -> cirq.Circuit:
    a = common.angles(x, x_max)
    q = cirq.LineQubit.range(len(a))
    ops = []
    for i in range(len(a) - 1):  # BUG: off-by-one, last feature never encoded
        ops.append(cirq.ry(a[i])(q[i]))
    return cirq.Circuit(ops)


def amplitude_circuit(x) -> cirq.Circuit:
    v = common.amplitude_ref(x)
    q = cirq.LineQubit.range(int(np.log2(len(v))))
    return cirq.Circuit(cirq.StatePreparationChannel(v).on(*q))


def basis_state(bits):
    return _sv(basis_circuit(bits), len(bits))


def angle_state(x, x_max=1.0):
    return _sv(angle_circuit(x, x_max), len(x))


def amplitude_state(x):
    return _sv(amplitude_circuit(x), int(np.ceil(np.log2(len(x)))))
