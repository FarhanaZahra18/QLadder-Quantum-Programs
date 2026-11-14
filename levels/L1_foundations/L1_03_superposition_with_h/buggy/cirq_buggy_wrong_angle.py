"""BUGGY VARIANT of L1-03 (Cirq).

Bug: RY(pi/4) used instead of H, thinking it makes an equal superposition.
It doesn't: P(1) = sin^2(pi/8) ~ 0.15, so results are ~85% "0", ~15% "1".
"""
from math import pi

import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(cirq.ry(pi / 4)(q), cirq.measure(q, key="m"))  # BUG: should be H


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}
