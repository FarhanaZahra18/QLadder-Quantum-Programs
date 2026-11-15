"""L6-08 BUGGY (cirq): missing_overlap_penalty.

The overlap penalty is dropped, so every "excited" level is just VQE again from a different start.
The results are still real eigenvalues of H, and still >= E0, so those checks pass. But each level
falls back to the ground state (overlap about 1 with level 0).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
QMAP = {q: i for i, q in enumerate(Q)}
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Z": cirq.Z}
H = cirq.PauliSum()
for _c, _label in common.TERMS:
    H += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(_label) if ch != "I"}, coefficient=_c)


def ansatz(t) -> cirq.Circuit:
    ops = [cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1])]
    for layer in range(common.LAYERS):
        ops += [cirq.CNOT(Q[0], Q[1]), cirq.ry(t[2 + 2 * layer]).on(Q[0]), cirq.ry(t[3 + 2 * layer]).on(Q[1])]
    return cirq.Circuit(ops)


def state(t) -> np.ndarray:
    return SIM.simulate(ansatz(t), qubit_order=Q).final_state_vector


def energy(t) -> float:
    return float(np.real(H.expectation_from_state_vector(state(t), QMAP)))


def penalty(s, previous) -> float:
    return 0.0                       # BUG: overlap penalty left out, so every level is plain VQE


def cost(t, previous) -> float:
    s = state(t)
    return float(np.real(H.expectation_from_state_vector(s, QMAP))) + penalty(s, previous)


def run_vqd(levels: int = 3):
    energies, states = [], []
    for k in range(levels):
        t = common.minimise(lambda x: cost(x, states), common.STARTS[k])
        energies.append(energy(t))
        states.append(state(t))
    return energies, states

