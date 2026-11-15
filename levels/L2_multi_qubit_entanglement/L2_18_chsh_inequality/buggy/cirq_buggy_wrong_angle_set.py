"""BUGGY VARIANT of L2-18 (Cirq).

Bug: wrong angle set: Bob's second angle has the wrong sign (-pi/4 instead of 3pi/4).
The four terms cancel and S = 0: the "test" finds no violation even though the state is maximally entangled.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4) -> cirq.Circuit:
    a, b = Q
    return cirq.Circuit(cirq.H(a), cirq.CNOT(a, b), cirq.ry(-alice_angle)(a), cirq.ry(-bob_angle)(b))


def correlation(a: float, b: float) -> float:
    zz = cirq.Z(Q[0]) * cirq.Z(Q[1])
    (val,) = cirq.Simulator().simulate_expectation_values(build_circuit(a, b), observables=[zz])
    return float(val.real)


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    c = build_circuit(a, b) + cirq.measure(*Q, key="m")
    m = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    return float(np.mean(np.where(m[:, 0] == m[:, 1], 1, -1)))


BAD_ANGLES = {**common.OPTIMAL, "b2": -common.np.pi / 4}  # BUG: should be 3pi/4


def S(angles: dict = BAD_ANGLES, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)

