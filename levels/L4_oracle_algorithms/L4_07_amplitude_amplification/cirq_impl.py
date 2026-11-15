"""L4-07 Amplitude amplification (Cirq). Same A, marking and reflection as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)


def prepare(angles):
    return [cirq.ry(t)(Q[i]) for i, t in enumerate(angles)]


def unprepare(angles):
    return [cirq.ry(-t)(Q[i]) for i, t in enumerate(angles)]


def mark(good):
    ops = []
    for w in good:
        xs = [cirq.X(Q[i]) for i, b in enumerate(w) if b == "0"]
        ops += xs + [cirq.CCZ(*Q)] + xs
    return ops


def reflect_about_start(angles):
    return (unprepare(angles)
            + [cirq.X.on_each(*Q), cirq.CCZ(*Q), cirq.X.on_each(*Q)]
            + prepare(angles))


def build_circuit(angles=common.SKEWED, good=("111",), k: int = 1) -> cirq.Circuit:
    ops = prepare(angles)
    for _ in range(k):
        ops += mark(good) + reflect_about_start(angles)
    return cirq.Circuit(ops)


def p_good(angles, good, k: int) -> float:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(angles, good, k), qubit_order=Q).final_state_vector
    probs = np.abs(sv) ** 2
    return float(sum(probs[int(w, 2)] for w in good))


if __name__ == "__main__":
    for angles, label in ((common.SKEWED, "skewed A"), (common.UNIFORM, "uniform A (= Grover)")):
        for good in common.GOOD_SETS:
            k_best = common.optimal_k(angles, good)
            ps = [round(p_good(angles, good, k), 3) for k in range(k_best + 2)]
            print(f"{label:20} good={good}: a = {common.a_good(angles, good):.4f}, best k = {k_best}, "
                  f"P(good) for k = 0..{k_best + 1}: {ps}")
