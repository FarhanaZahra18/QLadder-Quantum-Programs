"""BUGGY VARIANT of L1-12 (Cirq).

Bug: the Y-basis rotation forgets S-dagger and only applies H (that's the X basis!).
|+i> should give "0" every time in the Y basis, but gives 50/50.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H],
        "+i": [cirq.H, cirq.S], "-i": [cirq.H, cirq.S**-1]}
BASIS_CHANGE = {"Z": [], "X": [cirq.H], "Y": [cirq.H]}  # BUG: forgot S-dagger


def build_circuit(state: str = "+", basis: str = "X") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q) for g in PREP[state]], *[g(Q) for g in BASIS_CHANGE[basis]], cirq.I(Q))


def p0(state: str, basis: str) -> float:
    return float(abs(cirq.Simulator().simulate(build_circuit(state, basis)).final_state_vector[0]) ** 2)


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(state, basis) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}

