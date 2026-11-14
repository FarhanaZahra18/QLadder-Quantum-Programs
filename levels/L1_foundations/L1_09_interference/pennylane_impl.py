"""L1-09 Interference: H, phase, H (PennyLane).

P(1) = sin^2(phi / 2):  phi = 0 -> always 0,  phi = pi -> always 1.
"""
import numpy as np
import pennylane as qml


def _ops(phi: float) -> None:
    qml.Hadamard(wires=0)         # split
    qml.PhaseShift(phi, wires=0)  # phase on the |1> path
    qml.Hadamard(wires=0)         # recombine -> interference


def p1(phi: float) -> float:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        _ops(phi)
        return qml.probs(wires=0)

    return float(circuit()[1])


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(phi)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    for name, phi in [("0 (H H)", 0), ("pi/2 (S)", np.pi / 2), ("pi (Z)", np.pi)]:
        print(f"phi = {name:<9}  P(1) = {p1(phi):.3f}   counts: {sample(phi)}")
