"""BUGGY VARIANT of L2-01 (PennyLane).

Bug: bit-order (endianness) mistake. The conversion reverses the bitstring (code copied from Qiskit), but PennyLane is already big-endian.
X on qubit 0 should read "10" (qubit 0 first) but reads "01".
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
    return {k[::-1]: v for k, v in native_counts(b0, b1, shots, seed).items()}  # BUG: reverses, copied from Qiskit code

