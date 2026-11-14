"""L1-12 Measuring in the X and Y bases (PennyLane).

Rotate the axis onto Z, then measure:  X basis: H,  Y basis: S-dagger then H.
(PennyLane can also do this for you: qml.counts(qml.PauliX(0)) measures X directly.
We write the rotation by hand so you can see what's happening.)
"""
import numpy as np
import pennylane as qml

PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard],
        "+i": [qml.Hadamard, qml.S], "-i": [qml.Hadamard, qml.adjoint(qml.S)]}
BASIS_CHANGE = {"Z": [], "X": [qml.Hadamard], "Y": [qml.adjoint(qml.S), qml.Hadamard]}


def _ops(state: str, basis: str) -> None:
    for g in PREP[state]:
        g(wires=0)
    for g in BASIS_CHANGE[basis]:
        g(wires=0)


def p0(state: str, basis: str) -> float:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        _ops(state, basis)
        return qml.probs(wires=0)

    return float(circuit()[0])


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(state, basis)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    print("P(outcome 0)    Z-basis  X-basis  Y-basis")
    for s in PREP:
        print(f"  |{s:<2}>         " + "  ".join(f"{p0(s, b):>7.2f}" for b in "ZXY"))
    print("\n|+> vs |-> in Z basis:", measure("+", "Z"), measure("-", "Z"), " (look the same)")
    print("|+> vs |-> in X basis:", measure("+", "X"), measure("-", "X"), " (clearly different)")
