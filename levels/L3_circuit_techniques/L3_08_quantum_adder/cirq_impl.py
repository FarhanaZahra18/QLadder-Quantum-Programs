"""L3-08 Quantum half / full adder (Cirq). Same layouts as qiskit_impl.py."""
import cirq
import numpy as np


def half_adder(a, b, carry):
    return [cirq.TOFFOLI(a, b, carry), cirq.CNOT(a, b)]


def full_adder(a, b, cin, cout):
    return [cirq.TOFFOLI(a, b, cout), cirq.CNOT(a, b),
            cirq.TOFFOLI(b, cin, cout),
            cirq.CNOT(b, cin),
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


if __name__ == "__main__":
    print("Half adder  a b -> sum carry:", {f"{a}{b}": half(a, b) for a in (0, 1) for b in (0, 1)})
    print("Full adder  a b cin -> sum cout:")
    for a in (0, 1):
        print("   ", {f"{a}{b}{c}": full(a, b, c) for b in (0, 1) for c in (0, 1)})
    print("2-bit adder x + y:")
    for x in range(4):
        print("   ", "  ".join(f"{x}+{y}={add2(x, y)}" for y in range(4)))
