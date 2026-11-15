"""L2-12 No-cloning demo (Cirq).

CNOT copies |0> and |1>, but turns |+>|0> into a Bell state instead of |+>|+>.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H], "+i": [cirq.H, cirq.S]}
STATES = list(PREP)


def build_circuit(state: str = "+") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q[0]) for g in PREP[state]], cirq.CNOT(*Q))  # the "copier"


def _sv(c: cirq.Circuit) -> np.ndarray:
    c = c + cirq.Circuit(cirq.I.on_each(*Q))
    return cirq.Simulator().simulate(c, qubit_order=Q).final_state_vector


def clone_attempt(state: str) -> np.ndarray:
    return _sv(build_circuit(state))


def perfect_copy(state: str) -> np.ndarray:
    return _sv(cirq.Circuit(*[g(q) for q in Q for g in PREP[state]]))


def is_perfect_copy(state: str) -> bool:
    return common.fidelity(clone_attempt(state), perfect_copy(state)) > 1 - 1e-6


if __name__ == "__main__":
    print(build_circuit("+"))
    for s in STATES:
        f = common.fidelity(clone_attempt(s), perfect_copy(s))
        print(f"copy |{s}>:  fidelity with |{s}>|{s}> = {f:.2f}  ->  {'copied' if is_perfect_copy(s) else 'FAILED'}")
