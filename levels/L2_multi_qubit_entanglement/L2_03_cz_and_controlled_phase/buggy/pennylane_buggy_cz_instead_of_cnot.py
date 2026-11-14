"""BUGGY VARIANT of L2-03 (PennyLane).

Bug: CZ used where a CNOT was meant (the H gates around the target are missing).
On |10> a CNOT gives |11>, but this gives |10>: no flip at all, just an invisible sign on |11>.
"""
import numpy as np
import pennylane as qml


def _ops(gate: str, control: int, target: int, phi: float) -> None:
    if gate == "cz":
        qml.CZ(wires=[control, target])
    elif gate == "cp":
        qml.ControlledPhaseShift(phi, wires=[control, target])
    elif gate == "cnot_from_cz":
        qml.CZ(wires=[control, target])  # BUG: H gates on the target are missing, this is just CZ
    elif gate == "cnot":
        qml.CNOT(wires=[control, target])


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return np.asarray(qml.matrix(_ops, wire_order=[0, 1])(gate, control, target, phi))

