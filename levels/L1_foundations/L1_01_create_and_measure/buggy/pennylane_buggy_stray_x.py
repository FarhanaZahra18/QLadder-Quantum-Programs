"""BUGGY VARIANT of L1-01 (PennyLane).

Bug: a stray X gate left in from debugging flips the qubit to |1>.
Expected: always "0". Actual: always "1".
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.PauliX(wires=0)  # BUG: should not be here
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}
