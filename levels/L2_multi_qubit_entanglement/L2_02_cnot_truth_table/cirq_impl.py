"""L2-02 CNOT truth table (Cirq).

CNOT flips the TARGET only if the CONTROL is 1. Cirq: cirq.CNOT(control_qubit, target_qubit).
Cirq is already qubit-0-first (with qubit_order=Q), so no conversion is needed.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(b0: int = 1, b1: int = 0, control: int = 0, target: int = 1) -> cirq.Circuit:
    ops = ([cirq.X(Q[0])] if b0 else []) + ([cirq.X(Q[1])] if b1 else [])
    return cirq.Circuit(*ops, cirq.CNOT(Q[control], Q[target]))


def cnot_output(b0: int, b1: int, control: int = 0, target: int = 1) -> str:
    sv = cirq.Simulator().simulate(build_circuit(b0, b1, control, target), qubit_order=Q).final_state_vector
    return format(int(np.argmax(np.abs(sv))), "02b")


def sample(b0: int, b1: int, control: int = 0, target: int = 1, shots: int = 100) -> dict[str, int]:
    c = build_circuit(b0, b1, control, target) + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=42).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def truth_table(control: int = 0, target: int = 1) -> dict[str, str]:
    return {f"{b0}{b1}": cnot_output(b0, b1, control, target) for b0 in (0, 1) for b1 in (0, 1)}


if __name__ == "__main__":
    print(build_circuit(1, 0))
    print("Input q0q1 -> output, CNOT(control=0, target=1):", truth_table(0, 1))
    print("Input q0q1 -> output, CNOT(control=1, target=0):", truth_table(1, 0))
    print("Sampled, input 10:", sample(1, 0))
