"""L1-02 Bit flip with X (PennyLane).

The X gate is the quantum NOT: it flips |0> to |1>. Measuring gives 1 every time.
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.PauliX(wires=0)  # X gate: |0> -> |1>
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    print("Counts:", run())
