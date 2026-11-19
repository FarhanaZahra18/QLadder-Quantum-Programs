"""L6-15 BUGGY (qiskit): step_not_divided.

Each Trotter step uses dt = T instead of T / n, so n steps evolve for n * T, not T.
With n = 1 the circuit is identical to the correct one, and with h = 0 the start state |000> is an
eigenstate, so the result is right for any n. Every other case is wrong.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_15_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


def trotter_circuit(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> QuantumCircuit:
    dt = t                              # BUG: step length not divided by n, so the circuit evolves for n * T
    qc = QuantumCircuit(N)
    for _ in range(n):
        for q in range(N - 1):
            qc.rzz(-2 * j * dt, q, q + 1)
        for q in range(N):
            qc.rx(-2 * h * dt, q)
    return qc


def build_circuit():
    return trotter_circuit(2)


def state(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> np.ndarray:
    return Statevector.from_instruction(trotter_circuit(n, t, j, h)).reverse_qargs().data

