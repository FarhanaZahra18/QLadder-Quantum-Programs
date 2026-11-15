"""L3-02 Multi-controlled gates (Cirq).

cirq.X(target).controlled_by(*controls, control_values=[1, 0, 1])
control_values is in the SAME order as the controls: no reversing needed.
"""
import cirq
import numpy as np


def build_circuit(control_bits: str = "101", pattern: str | None = "101") -> cirq.Circuit:
    n = len(control_bits)
    pattern = pattern or "1" * n
    q = cirq.LineQubit.range(n + 1)
    prep = [cirq.X(q[i]) for i, b in enumerate(control_bits) if b == "1"]
    gate = cirq.X(q[n]).controlled_by(*q[:n], control_values=[int(c) for c in pattern])
    return cirq.Circuit(*prep, gate, cirq.I.on_each(*q))


def mcx_output(control_bits: str, pattern: str | None = None) -> int:
    n = len(control_bits)
    q = cirq.LineQubit.range(n + 1)
    sv = cirq.Simulator().simulate(build_circuit(control_bits, pattern), qubit_order=q).final_state_vector
    return int(np.argmax(np.abs(sv))) & 1   # target is the last (rightmost) bit


def fires_on(n: int, pattern: str | None = None) -> list[str]:
    inputs = [format(k, f"0{n}b") for k in range(2 ** n)]
    return [b for b in inputs if mcx_output(b, pattern)]


if __name__ == "__main__":
    print(build_circuit("101", "101"))
    print("3 controls, all-ones pattern fires on:", fires_on(3))
    print("3 controls, pattern 101 fires on:     ", fires_on(3, "101"))
    print("4 controls, pattern 0110 fires on:    ", fires_on(4, "0110"))
