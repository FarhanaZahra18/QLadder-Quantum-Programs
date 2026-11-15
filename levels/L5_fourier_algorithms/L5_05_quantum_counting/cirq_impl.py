"""L5-05 Quantum counting (Cirq). Same circuit as qiskit_impl.py.
Controlled powers of G: cirq.MatrixGate(G^k).controlled().on(control, *search); inverse QFT: cirq.qft(inverse=True).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 5


def outcome_probs(marked, t: int = T_COUNT) -> np.ndarray:
    q = cirq.LineQubit.range(t + common.N_SEARCH)
    count, search = q[:t], q[t:]
    G = common.grover_matrix(list(marked))
    ops = [cirq.H.on_each(*q)]
    for j in range(t):
        Gk = np.linalg.matrix_power(G, 2 ** (t - 1 - j))
        ops.append(cirq.MatrixGate(Gk).controlled().on(count[j], *search))
    ops.append(cirq.qft(*count, inverse=True))
    sv = cirq.Simulator(dtype=np.complex128).simulate(cirq.Circuit(ops), qubit_order=q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2 ** t, 2 ** common.N_SEARCH).sum(axis=1)


def count_marked(marked) -> int:
    m = int(np.argmax(outcome_probs(marked, T_COUNT)))
    return round(common.m_from_outcome(m, T_COUNT))


if __name__ == "__main__":
    print("true M | most likely m | P(m)  | M = 8 sin^2(pi m / 32) | counted")
    for M, marked in common.MARKED_SETS.items():
        p = outcome_probs(marked)
        m = int(np.argmax(p))
        print(f"  {M}    |      {m:2}       | {p[m]:.2f}  |        {common.m_from_outcome(m, T_COUNT):5.2f}           |   {count_marked(marked)}")
