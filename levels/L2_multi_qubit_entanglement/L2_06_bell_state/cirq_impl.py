"""L2-06 Bell state |Phi+> (Cirq).

H, then CNOT  ->  (|00> + |11>)/sqrt(2). Each qubit is random, but they always agree.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit() -> cirq.Circuit:
    return cirq.Circuit(cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1]))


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit())
    sv = statevector()
    print("Statevector (|00>,|01>,|10>,|11>):", sv)
    print("Counts:", sample(), "  <- only 00 and 11: the qubits always agree")
    print("Concurrence:", round(concurrence(sv), 3), "  (1 = maximally entangled)")
