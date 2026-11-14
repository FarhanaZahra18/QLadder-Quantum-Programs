"""L2-08 GHZ state (Cirq).

H on qubit 0, then CNOT chain 0->1->...->(n-1)  ->  (|0...0> + |1...1>)/sqrt(2).
"""
import cirq
import numpy as np


def build_circuit(n: int = 3) -> cirq.Circuit:
    q = cirq.LineQubit.range(n)
    c = cirq.Circuit(cirq.H(q[0]))
    for i in range(n - 1):   # n-1 CNOTs link all n qubits
        c.append(cirq.CNOT(q[i], q[i + 1]))
    return c


def statevector(n: int = 3) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(n), qubit_order=cirq.LineQubit.range(n)).final_state_vector


def sample(n: int = 3, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    q = cirq.LineQubit.range(n)
    c = build_circuit(n) + cirq.measure(*q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, f"0{n}b"): v for k, v in hist.items()}


if __name__ == "__main__":
    print(build_circuit(3))
    for n in (3, 5):
        print(f"GHZ-{n} counts:", sample(n), "  <- only all-0 or all-1")
