"""L2-13 Quantum teleportation (PennyLane).

Mid-circuit measurement: m = qml.measure(wire).  Classical control: qml.cond(m, qml.PauliX)(wire).
Bob checks by undoing the preparation: he must read 0 every time.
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
        qml.cond(m1, qml.PauliX)(wires=2)   # Bob's corrections
        qml.cond(m0, qml.PauliZ)(wires=2)
        qml.PhaseShift(-phi, wires=2)       # check: undo the preparation
        qml.RY(-theta, wires=2)
        return qml.counts(wires=2), qml.counts(op=[m0, m1])

    bob, alice = circuit()
    return ({str(k): int(v) for k, v in bob.items()},
            {"".join(str(int(b)) for b in k) if not isinstance(k, str) else k: int(v) for k, v in alice.items()})


if __name__ == "__main__":
    for theta, phi in [(0, 0), (np.pi, 0), (np.pi / 2, 0), (1.0, 0.5), (2.2, -1.3)]:
        bob, alice = run(theta, phi)
        print(f"teleport RY({theta:.2f}) P({phi:.2f}):  Bob's check {bob}   Alice's bits m0m1 {alice}")
