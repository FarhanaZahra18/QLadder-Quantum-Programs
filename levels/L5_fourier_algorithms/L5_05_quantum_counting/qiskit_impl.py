"""L5-05 Quantum counting (Qiskit).

How MANY items are marked? (Grover finds one; counting estimates M without finding any.)
Phase estimation (L5-04) on the Grover operator G, with the search register in |s> = H|000>:
  counting q0..q(t-1) (q0 = MSB), search q(t)..q(t+2)
  H on everything -> counting qubit j controls G^(2^(t-1-j)) -> inverse QFT on counting -> m
  phi = m / 2^t,   M_est = N sin^2(pi phi),  rounded.
t = 5 counting qubits are enough to count every M = 0..8 for N = 8.
!! UnitaryGate reads its matrix little-endian, so the (q0-first) G matrix goes on the search
   qubits in REVERSE order (L3-06).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 5


def inverse_qft(qc, q):
    n = len(q)
    for i in range(n // 2):
        qc.swap(q[i], q[n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
        qc.h(q[j])


def build_circuit(marked=("101",), t: int = T_COUNT) -> QuantumCircuit:
    count = list(range(t))
    search = list(range(t, t + common.N_SEARCH))
    G = common.grover_matrix(list(marked))
    qc = QuantumCircuit(t + common.N_SEARCH)
    qc.h(count + search)
    for j in count:
        Gk = np.linalg.matrix_power(G, 2 ** (t - 1 - j))
        qc.append(UnitaryGate(Gk, label=f"G^{2 ** (t - 1 - j)}").control(1), [j] + search[::-1])
    inverse_qft(qc, count)
    return qc


def outcome_probs(marked, t: int = T_COUNT) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(marked, t)).probabilities(list(range(t))[::-1])


def count_marked(marked) -> int:
    m = int(np.argmax(outcome_probs(marked, T_COUNT)))
    return round(common.m_from_outcome(m, T_COUNT))


if __name__ == "__main__":
    print(build_circuit(("101",)).draw())
    print("true M | most likely m | P(m)  | M = 8 sin^2(pi m / 32) | counted")
    for M, marked in common.MARKED_SETS.items():
        p = outcome_probs(marked)
        m = int(np.argmax(p))
        print(f"  {M}    |      {m:2}       | {p[m]:.2f}  |        {common.m_from_outcome(m, T_COUNT):5.2f}           |   {count_marked(marked)}")
