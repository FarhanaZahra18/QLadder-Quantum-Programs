"""L5-05 BUGGY (pennylane): counting_register_too_small.

Only 3 counting qubits instead of 5. The phase is then too coarse to count every M:
M = 0, 1, 4, 7, 8 still come out right (the usual test cases), but 2, 3, 5, 6 do not.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 3                                  # BUG: counting register too small (needs 5 for N = 8)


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
