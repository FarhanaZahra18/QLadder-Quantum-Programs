"""L3-08 BUGGY (cirq): carry_gate_order_swapped.

In the full adder the last Toffoli and CNOT are swapped, so the carry is computed
from the SUM instead of the incoming carry. Wrong only when a and b differ, so
"doubling" tests (x + x) never see it.
"""
import cirq
import numpy as np


def half_adder(a, b, carry):
    return [cirq.TOFFOLI(a, b, carry), cirq.CNOT(a, b)]


def full_adder(a, b, cin, cout):
    return [cirq.TOFFOLI(a, b, cout), cirq.CNOT(a, b),
            cirq.CNOT(b, cin),
            cirq.TOFFOLI(b, cin, cout),  # BUG: gate order swapped; carry now uses the sum, not cin
            cirq.CNOT(a, b)]


def _run(bits: str, ops_fn) -> str:
    q = cirq.LineQubit.range(len(bits))
    prep = [cirq.X(q[i]) for i, x in enumerate(bits) if x == "1"]
    circuit = cirq.Circuit(*prep, *ops_fn(q), cirq.I.on_each(*q))
    sv = cirq.Simulator().simulate(circuit, qubit_order=q).final_state_vector
    return format(int(np.argmax(np.abs(sv))), f"0{len(bits)}b")


def half(a: int, b: int) -> tuple[int, int]:
    out = _run(f"{a}{b}0", lambda q: half_adder(q[0], q[1], q[2]))
    return int(out[1]), int(out[2])


def full(a: int, b: int, cin: int) -> tuple[int, int]:
    out = _run(f"{a}{b}{cin}0", lambda q: full_adder(q[0], q[1], q[2], q[3]))
    return int(out[2]), int(out[3])


def add2_bits(x: int, y: int) -> str:
    return _run(f"{x & 1}{x >> 1}{y & 1}{y >> 1}00",
                lambda q: half_adder(q[0], q[2], q[4]) + full_adder(q[1], q[3], q[4], q[5]))


def add2(x: int, y: int) -> int:
    out = add2_bits(x, y)
    return int(out[2]) + 2 * int(out[4]) + 4 * int(out[5])


def a_restored(x: int, y: int) -> bool:
    out = add2_bits(x, y)
    return int(out[0]) + 2 * int(out[1]) == x
