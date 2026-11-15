"""L4-06 BUGGY (qiskit): iterations_ignore_marked_count.

The iteration count uses sqrt(N) instead of sqrt(N/M), i.e. assumes M = 1.
With one marked item it is perfect; with M = 2 or 3 it does TOO MANY iterations and overshoots.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N_QUBITS = 3


def _ccz(qc):
    qc.h(2)
    qc.ccx(0, 1, 2)
    qc.h(2)


def oracle(qc: QuantumCircuit, marked: list[str]):
    for w in marked:
        zeros = [i for i, b in enumerate(w) if b == "0"]
        if zeros:
            qc.x(zeros)
        _ccz(qc)
        if zeros:
            qc.x(zeros)


def diffusion(qc: QuantumCircuit):
    qc.h(range(N_QUBITS))
    qc.x(range(N_QUBITS))
    _ccz(qc)
    qc.x(range(N_QUBITS))
    qc.h(range(N_QUBITS))


def optimal_iterations(n: int, m: int) -> int:
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(1 / 2 ** n)))))   # BUG: ignores m (assumes one marked item)


def build_circuit(marked=("101",), iterations: int | None = None) -> QuantumCircuit:
    marked = list(marked)
    k = optimal_iterations(N_QUBITS, len(marked)) if iterations is None else iterations
    qc = QuantumCircuit(N_QUBITS)
    qc.h(range(N_QUBITS))
    for _ in range(k):
        oracle(qc, marked)
        diffusion(qc)
    return qc


def p_success(marked, iterations: int | None = None) -> float:
    probs = Statevector.from_instruction(build_circuit(marked, iterations)).reverse_qargs().probabilities()
    return float(sum(probs[int(w, 2)] for w in marked))
