"""L3-02 BUGGY (pennylane): wrong_control_order.

The control pattern is applied in the wrong qubit order, so the gate fires on the
REVERSED bitstring. Palindromes (111, 101, 0110) hide the bug; 110 reveals it.
"""
import pennylane as qml


def mcx_output(control_bits: str, pattern: str | None = None) -> int:
    n = len(control_bits)
    pattern = pattern or "1" * n
    dev = qml.device("default.qubit", wires=n + 1)

    @qml.qnode(dev)
    def circuit():
        for i, b in enumerate(control_bits):
            if b == "1":
                qml.PauliX(wires=i)
        qml.MultiControlledX(wires=list(range(n + 1)), control_values=[int(c) for c in pattern[::-1]])  # BUG: pattern reversed
        return qml.probs(wires=n)

    return round(float(circuit()[1]))


def fires_on(n: int, pattern: str | None = None) -> list[str]:
    inputs = [format(k, f"0{n}b") for k in range(2 ** n)]
    return [b for b in inputs if mcx_output(b, pattern)]
