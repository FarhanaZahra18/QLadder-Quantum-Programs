"""BUGGY VARIANT of L2-13 (Cirq).

Bug: Bob's corrections are wired to the wrong bits: X is controlled by m0 and Z by m1.
Teleportation still works whenever m0 = m1 (half the shots), so it fails only some of the time.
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
        cirq.X(q2).with_classical_controls("m0"),                 # BUG: corrections swapped
        cirq.Z(q2).with_classical_controls("m1"),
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

