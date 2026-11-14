"""BUGGY VARIANT of L2-11 (Cirq).

Bug: traces out the wrong qubit. The code passes the qubit to REMOVE (Qiskit habit), but Cirq expects the indices to KEEP.
Invisible on a Bell state (both halves look the same: I/2), caught on |+>|0>: you get |0><0| instead of |+><+|.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(state: str = "bell") -> cirq.Circuit:
    ops = [cirq.H(Q[0])] + ([cirq.CNOT(*Q)] if state == "bell" else [cirq.I(Q[1])])
    return cirq.Circuit(*ops)


def reduced(state: str, keep: int) -> np.ndarray:
    sv = cirq.Simulator().simulate(build_circuit(state), qubit_order=Q).final_state_vector
    return cirq.density_matrix_from_state_vector(sv, indices=[1 - keep])  # BUG: Qiskit habit, passes the qubit to remove

