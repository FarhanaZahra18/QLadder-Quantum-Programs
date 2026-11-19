"""L6-15 BUGGY (cirq): step_not_divided.

Each Trotter step uses dt = T instead of T / n, so n steps evolve for n * T, not T.
With n = 1 the circuit is identical to the correct one, and with h = 0 the start state |000> is an
eigenstate, so the result is right for any n. Every other case is wrong.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_15_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N)
SIM = cirq.Simulator(dtype=np.complex128)


def trotter_circuit(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> cirq.Circuit:
    dt = t                              # BUG: step length not divided by n, so the circuit evolves for n * T
    ops = []
    for _ in range(n):
        ops += [cirq.ZZPowGate(exponent=-2 * j * dt / np.pi, global_shift=-0.5).on(Q[q], Q[q + 1]) for q in range(N - 1)]
        ops += [cirq.rx(-2 * h * dt).on(q) for q in Q]
    return cirq.Circuit(ops)


def state(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> np.ndarray:
    return SIM.simulate(trotter_circuit(n, t, j, h), qubit_order=Q).final_state_vector

