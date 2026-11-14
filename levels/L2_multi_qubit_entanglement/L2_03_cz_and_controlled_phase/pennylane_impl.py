"""L2-03 CZ and controlled phase (PennyLane).

CZ: |11> -> -|11>.  CP(phi): |11> -> e^(i*phi)|11>.  CZ is symmetric.  H-CZ-H (on target) = CNOT.
qml.matrix(..., wire_order=[0, 1]) gives the matrix in qubit-0-first order.
"""
import numpy as np
import pennylane as qml


def _ops(gate: str, control: int, target: int, phi: float) -> None:
    if gate == "cz":
        qml.CZ(wires=[control, target])
    elif gate == "cp":
        qml.ControlledPhaseShift(phi, wires=[control, target])
    elif gate == "cnot_from_cz":
        qml.Hadamard(wires=target)
        qml.CZ(wires=[control, target])
        qml.Hadamard(wires=target)
    elif gate == "cnot":
        qml.CNOT(wires=[control, target])


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return np.asarray(qml.matrix(_ops, wire_order=[0, 1])(gate, control, target, phi))


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("CZ diagonal (|00>,|01>,|10>,|11>):", np.diag(unitary("cz")))
    print("CZ(0,1) == CZ(1,0)?", np.allclose(unitary("cz", 0, 1), unitary("cz", 1, 0)))
    print("CP(pi/2) diagonal:", np.diag(unitary("cp", phi=np.pi / 2)))
    print("H-CZ-H equals CNOT?", np.allclose(unitary("cnot_from_cz"), unitary("cnot")))
