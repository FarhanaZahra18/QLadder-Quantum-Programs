"""L3-01 Phase kickback (PennyLane).

CNOT on control |+>, target |->: control becomes |->, target unchanged.
Controlled-P(phi) on target |1>: the phase phi lands on the control.
"""
import numpy as np
import pennylane as qml

TARGET_PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard]}


def _cnot_ops(target: str) -> None:
    qml.Hadamard(wires=0)
    for g in TARGET_PREP[target]:
        g(wires=1)
    qml.CNOT(wires=[0, 1])


def cnot_state(target: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _cnot_ops(target)
        return qml.state()

    return np.asarray(circuit())


def control_flipped(target: str) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _cnot_ops(target)
        qml.Hadamard(wires=0)
        return qml.probs(wires=0)

    return float(circuit()[1])


def phase_kick(phi: float) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        qml.PauliX(wires=1)
        qml.ControlledPhaseShift(phi, wires=[0, 1])
        qml.Hadamard(wires=0)
        return qml.probs(wires=0)

    return float(circuit()[1])


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for t in TARGET_PREP:
        print(f"target |{t}>:  control flipped to |-> with probability {control_flipped(t):.2f}")
    print("state after CNOT with target |->:", cnot_state("-"), " = |->|->")
    for phi in (0, np.pi / 2, np.pi):
        print(f"controlled-P({phi:.2f}) on |1>: control reads 1 after H with P = {phase_kick(phi):.2f}")
