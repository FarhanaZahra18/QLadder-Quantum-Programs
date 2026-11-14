"""BUGGY VARIANT of L2-06 (Cirq).

Bug: H is applied to the TARGET (qubit 1) instead of the control (qubit 0).
The control stays |0>, so the CNOT never fires: result is |0>|+>, NOT entangled.
Counts show 00 and 01 (qubit 0 first), each ~50%.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit() -> cirq.Circuit:
    return cirq.Circuit(cirq.H(Q[1]), cirq.CNOT(Q[0], Q[1]))  # BUG: H on the target, should be Q[0]


def statevector() -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(), qubit_order=Q).final_state_vector


def sample(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit() + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def concurrence(sv: np.ndarray) -> float:
    """2|ad - bc| for a|00>+b|01>+c|10>+d|11>.  0 = product state, 1 = maximally entangled."""
    a, b, c, d = sv
    return float(2 * abs(a * d - b * c))

