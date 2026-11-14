"""BUGGY VARIANT of L2-08 (Cirq).

Bug: off-by-one in the CNOT loop: range(n - 2) instead of range(n - 1).
The last qubit is never linked, so it stays |0>. For n = 3 you get 000 and 110, not 000 and 111.
"""
import cirq
import numpy as np


def build_circuit(n: int = 3) -> cirq.Circuit:
    q = cirq.LineQubit.range(n)
    c = cirq.Circuit(cirq.H(q[0]))
    for i in range(n - 2):   # BUG: off-by-one, should be range(n - 1)
        c.append(cirq.CNOT(q[i], q[i + 1]))
    return c


def statevector(n: int = 3) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(n), qubit_order=cirq.LineQubit.range(n)).final_state_vector


def sample(n: int = 3, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    q = cirq.LineQubit.range(n)
    c = build_circuit(n) + cirq.measure(*q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, f"0{n}b"): v for k, v in hist.items()}

