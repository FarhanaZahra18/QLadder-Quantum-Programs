"""L3-09 Data encoding: basis, angle, amplitude (Cirq).

Amplitude encoding uses cirq.StatePreparationChannel(vector). Qubit 0 is the leftmost bit: no reversing.
The simulator uses complex128: Cirq defaults to complex64 (about 7 digits).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent / "common.py")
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
    for i in range(len(a)):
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


if __name__ == "__main__":
    data = [0.2, 0.5, 0.9]
    print(angle_circuit(data))
    print("basis '101'        :", np.round(basis_state("101").real, 3))
    print("angle", data, ":", np.round(angle_state(data).real, 3))
    print("amplitude [1,2,3,4]:", np.round(amplitude_state([1, 2, 3, 4]).real, 3))
    print("amplitude 5 values :", np.round(amplitude_state([1, 2, 3, 4, 5]).real, 3), "(padded to 8)")
