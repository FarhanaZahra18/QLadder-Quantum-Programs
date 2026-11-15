"""L4-08 BUGGY (cirq): coin_only_first_step.

The coin is tossed only on the first step; after that the walker just keeps going in both
directions (two spikes moving apart). After 1 step this is identical to the real walk.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
NP = common.N_POS
Q = cirq.LineQubit.range(NP + 1)
POS = Q[1:]


def shift():
    inc = [cirq.X(POS[j]).controlled_by(Q[0], *POS[j + 1:]) for j in range(NP)]
    return inc + [cirq.X(Q[0])] + inc[::-1] + [cirq.X(Q[0])]


def build_circuit(steps: int = 3) -> cirq.Circuit:
    ops = [cirq.X(POS[0]), cirq.H(Q[0]), cirq.S(Q[0])]
    for _ in range(steps):
        ops += [cirq.H(Q[0])] if _ == 0 else []  # BUG: coin tossed only on the first step
        ops += shift()
    return cirq.Circuit(ops)


def position_probs(steps: int) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(steps), qubit_order=Q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2, common.SITES).sum(axis=0)   # sum out the coin (leftmost bit)
