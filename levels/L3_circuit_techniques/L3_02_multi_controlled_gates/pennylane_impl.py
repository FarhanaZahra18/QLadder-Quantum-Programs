"""L3-02 Multi-controlled gates (PennyLane).

qml.MultiControlledX(wires=[c0, c1, ..., target], control_values=[1, 0, 1])
control_values is in the SAME order as the control wires: no reversing needed.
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
        qml.MultiControlledX(wires=list(range(n + 1)), control_values=[int(c) for c in pattern])
        return qml.probs(wires=n)

    return round(float(circuit()[1]))


def fires_on(n: int, pattern: str | None = None) -> list[str]:
    inputs = [format(k, f"0{n}b") for k in range(2 ** n)]
    return [b for b in inputs if mcx_output(b, pattern)]


if __name__ == "__main__":
    print("3 controls, all-ones pattern fires on:", fires_on(3))
    print("3 controls, pattern 101 fires on:     ", fires_on(3, "101"))
    print("4 controls, pattern 0110 fires on:    ", fires_on(4, "0110"))
