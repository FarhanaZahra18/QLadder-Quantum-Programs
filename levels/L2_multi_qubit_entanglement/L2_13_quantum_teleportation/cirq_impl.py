"""L2-13 Quantum teleportation (Cirq).

Classical control: gate.on(q).with_classical_controls("key") fires when that measurement was 1.
Bob checks by undoing the preparation: he must read 0 every time.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(3)


def build_circuit(theta: float = 1.0, phi: float = 0.5, check: bool = True) -> cirq.Circuit:
    q0, q1, q2 = Q
    phase = lambda a: cirq.ZPowGate(exponent=a / np.pi)
    c = cirq.Circuit(
        cirq.ry(theta)(q0), phase(phi)(q0),                       # the "unknown" state |psi>
        cirq.H(q1), cirq.CNOT(q1, q2),                            # Bell pair q1-q2
        cirq.CNOT(q0, q1), cirq.H(q0),                            # Alice's Bell measurement
        cirq.measure(q0, key="m0"), cirq.measure(q1, key="m1"),
        cirq.X(q2).with_classical_controls("m1"),                 # Bob's corrections
        cirq.Z(q2).with_classical_controls("m0"),
    )
    if check:
        c.append([phase(-phi)(q2), cirq.ry(-theta)(q2)])          # undo the preparation
    c.append(cirq.measure(q2, key="bob"))
    return c


def run(theta: float = 1.0, phi: float = 0.5, shots: int = 1000, seed: int | None = 42):
    res = cirq.Simulator(seed=seed).run(build_circuit(theta, phi), repetitions=shots)
    bob = {str(k): v for k, v in res.histogram(key="bob").items()}
    m = res.data
    alice = m.groupby(["m0", "m1"]).size()
    return bob, {f"{a}{b}": int(n) for (a, b), n in alice.items()}


if __name__ == "__main__":
    print(build_circuit())
    for theta, phi in [(0, 0), (np.pi, 0), (np.pi / 2, 0), (1.0, 0.5), (2.2, -1.3)]:
        bob, alice = run(theta, phi)
        print(f"teleport RY({theta:.2f}) P({phi:.2f}):  Bob's check {bob}   Alice's bits m0m1 {alice}")
