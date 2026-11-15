"""L4-08 BUGGY (qiskit): coin_only_first_step.

The coin is tossed only on the first step; after that the walker just keeps going in both
directions (two spikes moving apart). After 1 step this is identical to the real walk.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent.parent / "common.py")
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
        if _ == 0: qc.h(0)                       # BUG: coin tossed only on the first step
        shift(qc)
    return qc


def position_probs(steps: int) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(steps)).probabilities(POS[::-1])   # index = site
