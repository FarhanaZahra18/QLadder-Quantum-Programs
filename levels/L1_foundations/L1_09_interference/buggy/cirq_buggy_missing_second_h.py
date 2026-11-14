"""BUGGY VARIANT of L1-09 (Cirq).

Bug: the second H is missing, so the two paths never recombine.
Result is always 50/50, whatever the phase: no interference.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)


def build_circuit(phi: float = 0.0) -> cirq.Circuit:
    return cirq.Circuit(
        cirq.H(Q),                              # split
        cirq.ZPowGate(exponent=phi / np.pi)(Q), # phase on the |1> path
        # BUG: second H missing, paths never recombine
    )


def p1(phi: float) -> float:
    return float(np.abs(cirq.Simulator().simulate(build_circuit(phi)).final_state_vector[1]) ** 2)


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(phi) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}

