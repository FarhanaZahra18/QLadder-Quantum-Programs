"""BUGGY VARIANT of L1-03 (PennyLane).

Bug: RY(pi/4) used instead of H, thinking it makes an equal superposition.
It doesn't: P(1) = sin^2(pi/8) ~ 0.15, so results are ~85% "0", ~15% "1".
"""
from math import pi

import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.RY(pi / 4, wires=0)  # BUG: equal superposition needs RY(pi/2), or just H
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}
