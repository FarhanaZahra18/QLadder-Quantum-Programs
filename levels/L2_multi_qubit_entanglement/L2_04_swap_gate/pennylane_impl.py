"""L2-04 SWAP gate (PennyLane).

SWAP exchanges two qubits. 3 alternating CNOTs = SWAP. PennyLane is qubit-0-first already.
"""
import numpy as np
import pennylane as qml


def _ops(gate: str) -> None:
    if gate == "swap":
        qml.SWAP(wires=[0, 1])
    elif gate == "swap_from_cnots":
        qml.CNOT(wires=[0, 1])
        qml.CNOT(wires=[1, 0])  # middle CNOT points the OTHER way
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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("SWAP matrix (qubit 0 first):\n", unitary("swap").real)
    print("3 CNOTs == SWAP?", np.allclose(unitary("swap_from_cnots"), unitary("swap")))
    print("|+>|0> after SWAP:", move_plus_state(), "  = |0>|+>")
