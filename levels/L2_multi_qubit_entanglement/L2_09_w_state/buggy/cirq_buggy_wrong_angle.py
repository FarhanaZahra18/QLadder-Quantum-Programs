"""BUGGY VARIANT of L2-09 (Cirq).

Bug: wrong first angle, cos(theta/2) = sqrt(1/3) instead of sqrt(2/3) (the two are easy to mix up).
q0 = 1 now happens 2/3 of the time, so "100" shows up ~67% instead of ~33%.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(3)
THETA = 2 * np.arccos(np.sqrt(1 / 3))  # BUG: should be np.sqrt(2 / 3)


def build_circuit() -> cirq.Circuit:
    a, b, c = Q
    return cirq.Circuit(
        cirq.ry(THETA)(a),
        cirq.X(a), cirq.ry(np.pi / 2).controlled().on(a, b), cirq.X(a),
        cirq.X(c), cirq.CNOT(a, c), cirq.CNOT(b, c),
    )


def statevector() -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(), qubit_order=Q).final_state_vector


def sample(shots: int = 3000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit() + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "03b"): v for k, v in hist.items()}

