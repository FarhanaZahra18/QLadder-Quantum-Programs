"""BUGGY VARIANT of L2-04 (PennyLane).

Bug: all three CNOTs point the same way (copy-paste). Three identical CNOTs = one CNOT, not a SWAP.
Input |01> should become |10>, but stays |01>.
"""
import numpy as np
import pennylane as qml


def _ops(gate: str) -> None:
    if gate == "swap":
        qml.SWAP(wires=[0, 1])
    elif gate == "swap_from_cnots":
        qml.CNOT(wires=[0, 1])
        qml.CNOT(wires=[0, 1])  # BUG: middle CNOT must be reversed: [1, 0]
        qml.CNOT(wires=[0, 1])


def unitary(gate: str) -> np.ndarray:
    return np.asarray(qml.matrix(_ops, wire_order=[0, 1])(gate))


def move_plus_state(gate: str = "swap") -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        _ops(gate)
        return qml.state()

    return np.asarray(circuit())

