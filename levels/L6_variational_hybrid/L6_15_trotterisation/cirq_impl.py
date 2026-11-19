"""L6-15 Time evolution with Trotterisation (Cirq). Same Trotter circuit as qiskit_impl.py:
cirq.ZZPowGate(exponent=-2 J dt / pi, global_shift=-0.5) = exp(+i J dt ZZ) on each bond, cirq.rx(-2 h dt) on each qubit.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_15_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N)
SIM = cirq.Simulator(dtype=np.complex128)


def trotter_circuit(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> cirq.Circuit:
    dt = t / n
    ops = []
    for _ in range(n):
        ops += [cirq.ZZPowGate(exponent=-2 * j * dt / np.pi, global_shift=-0.5).on(Q[q], Q[q + 1]) for q in range(N - 1)]
        ops += [cirq.rx(-2 * h * dt).on(q) for q in Q]
    return cirq.Circuit(ops)


def state(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> np.ndarray:
    return SIM.simulate(trotter_circuit(n, t, j, h), qubit_order=Q).final_state_vector


if __name__ == "__main__":
    print(trotter_circuit(2))
    exact = common.exact_state()
    print("steps n | infidelity 1 - F | <Z0>")
    for n in common.STEPS:
        s = state(n)
        print(f"{n:7} | {1 - common.fidelity(s, exact):.2e}          | {common.z0(s):+.5f}")
