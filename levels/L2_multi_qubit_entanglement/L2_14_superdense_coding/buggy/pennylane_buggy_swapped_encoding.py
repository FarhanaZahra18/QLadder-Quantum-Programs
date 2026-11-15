"""BUGGY VARIANT of L2-14 (PennyLane).

Bug: Alice's encoding table is swapped (X for m0, Z for m1).
"00" and "11" still arrive correctly, but "01" arrives as "10" and vice versa.
"""
import pennylane as qml

MESSAGES = ["00", "01", "10", "11"]


def send(message: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    m0, m1 = int(message[0]), int(message[1])
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)       # shared Bell pair
        qml.CNOT(wires=[0, 1])
        if m0:
            qml.PauliX(wires=0)     # BUG: encoding table swapped, X should follow m1
        if m1:
            qml.PauliZ(wires=0)
        qml.CNOT(wires=[0, 1])      # Bob: Bell measurement
        qml.Hadamard(wires=0)
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


def receive_once(message: str, seed: int | None = None) -> str:
    (bits,) = send(message, shots=1, seed=seed)
    return bits

