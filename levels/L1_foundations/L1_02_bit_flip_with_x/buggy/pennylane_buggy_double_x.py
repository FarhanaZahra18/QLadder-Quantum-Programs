"""BUGGY VARIANT of L1-02 (PennyLane).

Bug: X applied twice (copy-paste). X·X = I, so the flip cancels out.
Expected: always "1". Actual: always "0".
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.PauliX(wires=0)
        qml.PauliX(wires=0)  # BUG: duplicated line undoes the first X
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}
