"""BUGGY VARIANT of L2-10 (PennyLane).

Bug: H and CNOT applied in the wrong order. To undo "H then CNOT" you must do "CNOT then H".
The result is no longer a single definite bitstring, so one shot can't identify the state.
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
    qml.Hadamard(wires=0)   # BUG: wrong order, must undo the CNOT first
    qml.CNOT(wires=[0, 1])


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

