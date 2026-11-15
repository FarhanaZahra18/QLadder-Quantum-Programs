"""L3-02 BUGGY (cirq): wrong_control_order.

The control pattern is applied in the wrong qubit order, so the gate fires on the
REVERSED bitstring. Palindromes (111, 101, 0110) hide the bug; 110 reveals it.
"""
import cirq
import numpy as np


def build_circuit(control_bits: str = "101", pattern: str | None = "101") -> cirq.Circuit:
    n = len(control_bits)
    pattern = pattern or "1" * n
    q = cirq.LineQubit.range(n + 1)
    prep = [cirq.X(q[i]) for i, b in enumerate(control_bits) if b == "1"]
    gate = cirq.X(q[n]).controlled_by(*q[:n], control_values=[int(c) for c in pattern[::-1]])  # BUG: pattern reversed
    return cirq.Circuit(*prep, gate, cirq.I.on_each(*q))


def mcx_output(control_bits: str, pattern: str | None = None) -> int:
    n = len(control_bits)
    q = cirq.LineQubit.range(n + 1)
    sv = cirq.Simulator().simulate(build_circuit(control_bits, pattern), qubit_order=q).final_state_vector
    return int(np.argmax(np.abs(sv))) & 1   # target is the last (rightmost) bit


def fires_on(n: int, pattern: str | None = None) -> list[str]:
    inputs = [format(k, f"0{n}b") for k in range(2 ** n)]
    return [b for b in inputs if mcx_output(b, pattern)]
