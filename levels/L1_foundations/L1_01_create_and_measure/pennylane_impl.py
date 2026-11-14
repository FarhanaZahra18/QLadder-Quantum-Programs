"""L1-01 Create and measure one qubit (PennyLane).

A new qubit always starts in |0>. Measuring it gives 0 every time.
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)  # one qubit (wire 0), starts in |0>

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        return qml.counts(wires=0)  # measure wire 0 and count the results

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    print("Counts:", run())
