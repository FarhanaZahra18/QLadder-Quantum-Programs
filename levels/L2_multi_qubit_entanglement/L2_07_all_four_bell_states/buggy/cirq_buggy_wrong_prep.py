"""BUGGY VARIANT of L2-07 (Cirq).

Bug: wrong preparation flags for Phi-: (0, 1) instead of (1, 0), i.e. X on the wrong qubit.
"phi_minus" actually produces Psi+: the qubits disagree instead of agreeing, and the sign is +.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)
PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (0, 1), "psi_minus": (1, 1)}  # BUG: phi_minus needs (1, 0)


def build_circuit(name: str = "psi_minus") -> cirq.Circuit:
    x, y = PREP[name]
    prep = ([cirq.X(Q[0])] if x else []) + ([cirq.X(Q[1])] if y else [])
    return cirq.Circuit(*prep, cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1]))


def statevector(name: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(name), qubit_order=Q).final_state_vector


def sample(name: str, basis: str = "Z", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(name)
    if basis == "X":
        c.append(cirq.H.on_each(*Q))
    c.append(cirq.measure(*Q, key="m"))
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}

