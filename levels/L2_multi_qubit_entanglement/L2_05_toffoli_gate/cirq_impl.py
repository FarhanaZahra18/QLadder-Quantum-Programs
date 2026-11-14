"""L2-05 Toffoli gate, CCX (Cirq).

q2 -> q2 XOR (q0 AND q1).  cirq.TOFFOLI(control1, control2, target)  (alias: cirq.CCX).
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(3)


def build_circuit(b0: int = 1, b1: int = 1, b2: int = 0) -> cirq.Circuit:
    prep = [cirq.X(Q[i]) for i, b in enumerate((b0, b1, b2)) if b]
    return cirq.Circuit(*prep, cirq.TOFFOLI(Q[0], Q[1], Q[2]))


def toffoli_output(b0: int, b1: int, b2: int) -> str:
    sv = cirq.Simulator().simulate(build_circuit(b0, b1, b2), qubit_order=Q).final_state_vector
    return format(int(np.argmax(np.abs(sv))), "03b")


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])


if __name__ == "__main__":
    print(build_circuit())
    print("Truth table (q0 q1 q2 -> out):", truth_table())
    print("AND:", {f"{a} AND {b}": quantum_and(a, b) for a in (0, 1) for b in (0, 1)})
