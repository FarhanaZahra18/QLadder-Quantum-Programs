"""L2-10 Bell basis measurement (PennyLane).

Bell state -> CNOT(0,1) -> H(0) -> measure:  Phi+ 00, Psi+ 01, Phi- 10, Psi- 11.
"""
import pennylane as qml

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}
DECODE = {"00": "phi_plus", "01": "psi_plus", "10": "phi_minus", "11": "psi_minus"}


def _prepare(name: str) -> None:
    x, y = PREP[name]
    if x:
        qml.PauliX(wires=0)
    if y:
        qml.PauliX(wires=1)
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])


def _bell_measurement() -> None:
    qml.CNOT(wires=[0, 1])  # undo the CNOT first...
    qml.Hadamard(wires=0)   # ...then undo the H


def measure(name: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _prepare(name)
        _bell_measurement()
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


def identify(name: str, seed: int | None = None) -> str:
    (bits,) = measure(name, shots=1, seed=seed)
    return DECODE[bits]


if __name__ == "__main__":
    for n in PREP:
        print(f"{n:<10} -> counts {measure(n)}  -> identified as {identify(n)}")
