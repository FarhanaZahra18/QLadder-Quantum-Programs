"""BUGGY VARIANT of L2-02 (Cirq).

Bug: control and target swapped in the CNOT call.
Input 10 (q0=1) should give 11, but gives 10; input 01 should stay 01 but gives 11.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def build_circuit(b0: int = 1, b1: int = 0, control: int = 0, target: int = 1) -> cirq.Circuit:
    ops = ([cirq.X(Q[0])] if b0 else []) + ([cirq.X(Q[1])] if b1 else [])
    return cirq.Circuit(*ops, cirq.CNOT(Q[target], Q[control]))  # BUG: control and target swapped


def cnot_output(b0: int, b1: int, control: int = 0, target: int = 1) -> str:
    sv = cirq.Simulator().simulate(build_circuit(b0, b1, control, target), qubit_order=Q).final_state_vector
    return format(int(np.argmax(np.abs(sv))), "02b")


def sample(b0: int, b1: int, control: int = 0, target: int = 1, shots: int = 100) -> dict[str, int]:
    c = build_circuit(b0, b1, control, target) + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=42).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def truth_table(control: int = 0, target: int = 1) -> dict[str, str]:
    return {f"{b0}{b1}": cnot_output(b0, b1, control, target) for b0 in (0, 1) for b1 in (0, 1)}

