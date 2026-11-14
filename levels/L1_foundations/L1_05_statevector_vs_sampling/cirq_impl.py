"""L1-05 Statevector vs sampling (Cirq).

Two ways to look at a quantum state:
  1. Statevector: the exact amplitudes (only possible in a simulator).
  2. Sampling: measure many times and count (what real hardware gives you).
|+> and |-> have DIFFERENT statevectors but give the SAME counts.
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
    return np.abs(statevector(state)) ** 2  # Born rule: probability = |amplitude|^2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(state) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for s in ("plus", "minus"):
        print(f"|{s}>  amplitudes: {statevector(s)}  probabilities: {probabilities(s)}  counts: {sample(s)}")
