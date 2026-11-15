"""L3-08 Quantum half / full adder (PennyLane). Same layouts as qiskit_impl.py."""
import numpy as np
import pennylane as qml


def half_adder(a, b, carry):
    qml.Toffoli(wires=[a, b, carry])
    qml.CNOT(wires=[a, b])


def full_adder(a, b, cin, cout):
    qml.Toffoli(wires=[a, b, cout])
    qml.CNOT(wires=[a, b])
    qml.Toffoli(wires=[b, cin, cout])
    qml.CNOT(wires=[b, cin])
    qml.CNOT(wires=[a, b])


def _run(bits: str, body) -> str:
    n = len(bits)

    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        for i, x in enumerate(bits):
            if x == "1":
                qml.PauliX(wires=i)
        body()
        return qml.probs(wires=list(range(n)))
    return format(int(np.argmax(circuit())), f"0{n}b")   # wire 0 is the leftmost bit


def half(a: int, b: int) -> tuple[int, int]:
    out = _run(f"{a}{b}0", lambda: half_adder(0, 1, 2))
    return int(out[1]), int(out[2])


def full(a: int, b: int, cin: int) -> tuple[int, int]:
    out = _run(f"{a}{b}{cin}0", lambda: full_adder(0, 1, 2, 3))
    return int(out[2]), int(out[3])


def add2_bits(x: int, y: int) -> str:
    def body():
        half_adder(0, 2, 4)
        full_adder(1, 3, 4, 5)
    return _run(f"{x & 1}{x >> 1}{y & 1}{y >> 1}00", body)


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
