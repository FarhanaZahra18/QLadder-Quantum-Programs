"""BUGGY VARIANT of L2-13 (PennyLane).

Bug: Bob's corrections are wired to the wrong bits: X is controlled by m0 and Z by m1.
Teleportation still works whenever m0 = m1 (half the shots), so it fails only some of the time.
"""
import numpy as np
import pennylane as qml


def run(theta: float = 1.0, phi: float = 0.5, shots: int = 1000, seed: int | None = 42):
    dev = qml.device("default.qubit", wires=3, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.RY(theta, wires=0)          # the "unknown" state |psi>
        qml.PhaseShift(phi, wires=0)
        qml.Hadamard(wires=1)           # Bell pair q1-q2
        qml.CNOT(wires=[1, 2])
        qml.CNOT(wires=[0, 1])          # Alice's Bell measurement
        qml.Hadamard(wires=0)
        m0 = qml.measure(0)
        m1 = qml.measure(1)
        qml.cond(m0, qml.PauliX)(wires=2)   # BUG: corrections swapped, X needs m1 and Z needs m0
        qml.cond(m1, qml.PauliZ)(wires=2)
        qml.PhaseShift(-phi, wires=2)       # check: undo the preparation
        qml.RY(-theta, wires=2)
        return qml.counts(wires=2), qml.counts(op=[m0, m1])

    bob, alice = circuit()
    return ({str(k): int(v) for k, v in bob.items()},
            {"".join(str(int(b)) for b in k) if not isinstance(k, str) else k: int(v) for k, v in alice.items()})

