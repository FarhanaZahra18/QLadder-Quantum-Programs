"""L1-09 Interference: H, phase, H (Cirq).

P(1) = sin^2(phi / 2):  phi = 0 -> always 0,  phi = pi -> always 1.
Cirq's phase gate: cirq.ZPowGate(exponent=phi/pi) = diag(1, e^(i*phi)).
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)


def build_circuit(phi: float = 0.0) -> cirq.Circuit:
    return cirq.Circuit(
        cirq.H(Q),                              # split
        cirq.ZPowGate(exponent=phi / np.pi)(Q), # phase on the |1> path
        cirq.H(Q),                              # recombine -> interference
    )


def p1(phi: float) -> float:
    return float(np.abs(cirq.Simulator().simulate(build_circuit(phi)).final_state_vector[1]) ** 2)


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(phi) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


if __name__ == "__main__":
    print(build_circuit(np.pi / 2))
    for name, phi in [("0 (H H)", 0), ("pi/2 (S)", np.pi / 2), ("pi (Z)", np.pi)]:
        print(f"phi = {name:<9}  P(1) = {p1(phi):.3f}   counts: {sample(phi)}")
