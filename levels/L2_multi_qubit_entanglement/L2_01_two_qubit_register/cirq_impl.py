"""L2-01 Two-qubit register and bit ordering (Cirq).

Cirq is big-endian: the first qubit in the measurement is the LEFTMOST bit. X on qubit 0 -> "10".
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(b0: int = 1, b1: int = 0, h0: bool = False) -> cirq.Circuit:
    ops = ([cirq.X(Q[0])] if b0 else []) + ([cirq.X(Q[1])] if b1 else []) + ([cirq.H(Q[0])] if h0 else [])
    return cirq.Circuit(*ops, cirq.I.on_each(*Q))


def statevector(b0: int, b1: int, h0: bool = False) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(b0, b1, h0), qubit_order=Q).final_state_vector


def native_counts(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(b0, b1) + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}  # "02b": always 2 digits, e.g. 2 -> "10"


def counts_q0_first(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    return native_counts(b0, b1, shots, seed)  # already qubit 0 on the left


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit(1, 0))
    print("X on qubit 0 only:")
    print("  native Cirq bitstring:", native_counts(1, 0), "  <- qubit 0 is on the LEFT")
    print("  qubit-0-first        :", counts_q0_first(1, 0))
    print("  statevector          :", statevector(1, 0), " (index 2 = |q0 q1> = |10>)")
    print("H on qubit 0 only, statevector:", statevector(0, 0, h0=True))
