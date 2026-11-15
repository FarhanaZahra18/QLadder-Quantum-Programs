"""L5-05 Quantum counting (PennyLane). Same circuit as qiskit_impl.py.
Controlled powers of G: qml.ControlledQubitUnitary(G^k, wires=[control] + search) (matrix is wire-order,
no reversing needed); inverse QFT: qml.adjoint(qml.QFT).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 5


def outcome_probs(marked, t: int = T_COUNT) -> np.ndarray:
    count = list(range(t))
    search = list(range(t, t + common.N_SEARCH))
    G = common.grover_matrix(list(marked))

    @qml.qnode(qml.device("default.qubit", wires=t + common.N_SEARCH))
    def circuit():
        for w in count + search:
            qml.Hadamard(wires=w)
        for j in count:
            qml.ControlledQubitUnitary(np.linalg.matrix_power(G, 2 ** (t - 1 - j)), wires=[j] + search)
        qml.adjoint(qml.QFT)(wires=count)
        return qml.probs(wires=count)
    return np.asarray(circuit())


def count_marked(marked) -> int:
    m = int(np.argmax(outcome_probs(marked, T_COUNT)))
    return round(common.m_from_outcome(m, T_COUNT))


if __name__ == "__main__":
    print("true M | most likely m | P(m)  | M = 8 sin^2(pi m / 32) | counted")
    for M, marked in common.MARKED_SETS.items():
        p = outcome_probs(marked)
        m = int(np.argmax(p))
        print(f"  {M}    |      {m:2}       | {p[m]:.2f}  |        {common.m_from_outcome(m, T_COUNT):5.2f}           |   {count_marked(marked)}")
