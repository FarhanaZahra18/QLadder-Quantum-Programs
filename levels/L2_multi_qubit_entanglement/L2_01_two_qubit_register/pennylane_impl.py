"""L2-01 Two-qubit register and bit ordering (PennyLane).

PennyLane is big-endian: wire 0 is the LEFTMOST bit. X on wire 0 -> "10".
"""
import numpy as np
import pennylane as qml


def _ops(b0: int, b1: int, h0: bool) -> None:
    if b0:
        qml.PauliX(wires=0)
    if b1:
        qml.PauliX(wires=1)
    if h0:
        qml.Hadamard(wires=0)


def statevector(b0: int, b1: int, h0: bool = False) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops(b0, b1, h0)
        return qml.state()

    return np.asarray(circuit())  # index = b0*2 + b1 in PennyLane


def native_counts(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(b0, b1, False)
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


def counts_q0_first(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    return native_counts(b0, b1, shots, seed)  # already qubit 0 on the left


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("X on wire 0 only:")
    print("  native PennyLane bitstring:", native_counts(1, 0), "  <- wire 0 is on the LEFT")
    print("  qubit-0-first             :", counts_q0_first(1, 0))
    print("  statevector               :", statevector(1, 0), " (index 2 = |q0 q1> = |10>)")
    print("H on wire 0 only, statevector:", statevector(0, 0, h0=True))
