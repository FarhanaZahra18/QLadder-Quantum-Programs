"""BUGGY VARIANT of L2-01 (Cirq).

Bug: bit-order (endianness) mistake. The conversion reverses the bitstring (code copied from Qiskit), but Cirq is already big-endian.
X on qubit 0 should read "10" (qubit 0 first) but reads "01".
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
    return {k[::-1]: v for k, v in native_counts(b0, b1, shots, seed).items()}  # BUG: reverses, copied from Qiskit code

