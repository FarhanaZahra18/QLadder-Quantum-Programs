"""L4-06 Grover search, 3 qubits: optimal number of iterations (Cirq). CCZ is cirq.CCZ."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_06_common", Path(__file__).parent / "common.py")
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
    return int(np.floor(np.pi / (4 * np.arcsin(np.sqrt(m / 2 ** n)))))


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


if __name__ == "__main__":
    print("marked               | M | best k | P(success) for k = 0..6                    | at best k")
    for marked in common.MARKED_SETS:
        m = len(marked)
        ps = [round(p_success(marked, k), 3) for k in range(7)]
        print(f"{str(marked):20} | {m} |   {optimal_iterations(3, m)}    | {ps} | {p_success(marked):.3f}")
