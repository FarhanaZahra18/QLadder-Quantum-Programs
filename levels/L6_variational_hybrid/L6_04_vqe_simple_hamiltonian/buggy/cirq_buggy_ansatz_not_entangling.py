"""L6-04 BUGGY (cirq): ansatz_not_entangling.

The CNOT is missing, so the ansatz can only make product states and can never reach the entangled
singlet. VQE still runs smoothly: the energy falls, the optimiser converges, and the result obeys the
variational bound E >= E0. It just converges to -1 (the best product state) instead of -3.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = []                  # BUG: no entangling gate, so the ansatz only makes product states
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def ansatz(t) -> cirq.Circuit:
    ops = [cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1])]
    ops += [cirq.CNOT(Q[c], Q[tgt]) for c, tgt in ENTANGLERS]
    ops += [cirq.ry(t[2]).on(Q[0]), cirq.ry(t[3]).on(Q[1])]
    return cirq.Circuit(ops)


def energy_fn(terms=common.HEISENBERG):
    H = cirq.PauliSum()
    for c, label in terms:
        H += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(label) if ch != "I"}, coefficient=c)
    return lambda t: float(np.real(SIM.simulate_expectation_values(ansatz(t), observables=[H])[0]))


def state(t) -> np.ndarray:
    return SIM.simulate(ansatz(t), qubit_order=Q).final_state_vector


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))

