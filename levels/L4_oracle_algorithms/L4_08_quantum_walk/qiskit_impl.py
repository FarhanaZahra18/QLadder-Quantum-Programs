"""L4-08 Discrete-time quantum walk on a cycle of 16 sites (Qiskit).

q0 = coin, q1..q4 = position 0..15 (q1 is the most significant bit). Start at site 8,
coin in (|0> + i|1>)/sqrt(2) so the walk is left-right symmetric.
Each step:  COIN  = H on q0
            SHIFT = position + 1 if coin = 1, position - 1 if coin = 0 (mod 16)
+1 flips each position bit when the coin and all LOWER bits are 1 (top bit first);
-1 is the same gates in reverse order, with the coin negated.
Unlike a classical random walk, the paths INTERFERE: the spread grows like t (ballistic), not sqrt(t).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
NP = common.N_POS
POS = list(range(1, NP + 1))                     # q1 (MSB) .. q4 (LSB)


def _increment(qc):
    for j in range(NP):                          # top bit first
        target = POS[j]
        controls = [0] + POS[j + 1:]             # coin + all lower bits
        qc.mcx(controls, target)


def _decrement(qc):
    for j in reversed(range(NP)):
        qc.mcx([0] + POS[j + 1:], POS[j])


def shift(qc):
    _increment(qc)                               # coin = 1: +1
    qc.x(0)
    _decrement(qc)                               # coin = 0: -1
    qc.x(0)


def build_circuit(steps: int = 3) -> QuantumCircuit:
    qc = QuantumCircuit(NP + 1)
    qc.x(POS[0])                                 # start at site 8 = 1000
    qc.h(0)
    qc.s(0)                                      # coin (|0> + i|1>)/sqrt(2)
    for _ in range(steps):
        qc.barrier()
        qc.h(0)                                  # coin toss every step
        shift(qc)
    return qc


def position_probs(steps: int) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(steps)).probabilities(POS[::-1])   # index = site


if __name__ == "__main__":
    print(build_circuit(1).draw())
    print("t | spread quantum | spread classical | P(back at start) quantum vs classical")
    for t in range(8):
        p, c = position_probs(t), common.classical_probs(t)
        print(f"{t} |     {common.spread(p):.3f}      |      {common.spread(c):.3f}       | {p[common.START]:.3f} vs {c[common.START]:.3f}")
    print("t = 7, P(site 0..15):", np.round(position_probs(7), 3))
