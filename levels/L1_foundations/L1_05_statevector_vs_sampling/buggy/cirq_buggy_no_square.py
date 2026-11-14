"""BUGGY VARIANT of L1-05 (Cirq).

Bug: uses the amplitudes directly as probabilities (forgot to square).
For |-> this gives [0.707, -0.707]: a "negative probability" that doesn't sum to 1.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)


def build_circuit(state: str = "plus") -> cirq.Circuit:
    c = cirq.Circuit(cirq.H(Q))   # |0> -> |+>
    if state == "minus":
        c.append(cirq.Z(Q))       # |+> -> |->
    return c


def statevector(state: str = "plus") -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(state)).final_state_vector  # exact amplitudes


def probabilities(state: str = "plus") -> np.ndarray:
    return np.real(statevector(state))  # BUG: should be np.abs(...) ** 2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(state) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}

