"""BUGGY VARIANT of L2-05 (Cirq).

Bug: one control is missing, so it's a CNOT from qubit 0, not a Toffoli.
The target flips whenever q0 = 1, so "1 AND 0" wrongly gives 1.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(3)


def build_circuit(b0: int = 1, b1: int = 1, b2: int = 0) -> cirq.Circuit:
    prep = [cirq.X(Q[i]) for i, b in enumerate((b0, b1, b2)) if b]
    return cirq.Circuit(*prep, cirq.CNOT(Q[0], Q[2]))  # BUG: second control missing


def toffoli_output(b0: int, b1: int, b2: int) -> str:
    sv = cirq.Simulator().simulate(build_circuit(b0, b1, b2), qubit_order=Q).final_state_vector
    return format(int(np.argmax(np.abs(sv))), "03b")


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])

