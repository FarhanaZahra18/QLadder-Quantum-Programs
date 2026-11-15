"""L4-06 BUGGY (cirq): iterations_ignore_marked_count.

The iteration count uses sqrt(N) instead of sqrt(N/M), i.e. assumes M = 1.
With one marked item it is perfect; with M = 2 or 3 it does TOO MANY iterations and overshoots.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N_QUBITS = 3
Q = cirq.LineQubit.range(N_QUBITS)


def oracle(marked):
    ops = []
    for w in marked:
        xs = [cirq.X(Q[i]) for i, b in enumerate(w) if b == "0"]
        ops += xs + [cirq.CCZ(*Q)] + xs
    return ops


def diffusion():
    return [cirq.H.on_each(*Q), cirq.X.on_each(*Q), cirq.CCZ(*Q), cirq.X.on_each(*Q), cirq.H.on_each(*Q)]


def optimal_iterations(n: int, m: int) -> int:
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(1 / 2 ** n)))))   # BUG: ignores m (assumes one marked item)


def build_circuit(marked=("101",), iterations: int | None = None) -> cirq.Circuit:
    marked = list(marked)
    k = optimal_iterations(N_QUBITS, len(marked)) if iterations is None else iterations
    ops = [cirq.H.on_each(*Q)]
    for _ in range(k):
        ops += oracle(marked) + diffusion()
    return cirq.Circuit(ops)


def p_success(marked, iterations: int | None = None) -> float:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(marked, iterations), qubit_order=Q).final_state_vector
    probs = np.abs(sv) ** 2
    return float(sum(probs[int(w, 2)] for w in marked))
