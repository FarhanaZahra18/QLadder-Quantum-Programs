"""L4-06 Grover search, 3 qubits: optimal number of iterations (Qiskit).

N = 8 items, M marked. Each iteration = oracle (flip the sign of every marked |w>) + diffusion.
P(success) rises, peaks, then FALLS again: more iterations is not better.
Optimal k = floor(pi / (4 theta)), theta = asin(sqrt(M / N)):  M = 1 -> 2,  M = 2 -> 1,  M = 3 -> 1.
CCZ is built as H . CCX . H on the last qubit.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l4_06_common", Path(__file__).parent / "common.py")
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
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(m / 2 ** n)))))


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


if __name__ == "__main__":
    print("marked               | M | best k | P(success) for k = 0..6                    | at best k")
    for marked in common.MARKED_SETS:
        m = len(marked)
        ps = [round(p_success(marked, k), 3) for k in range(7)]
        print(f"{str(marked):20} | {m} |   {optimal_iterations(3, m)}    | {ps} | {p_success(marked):.3f}")
