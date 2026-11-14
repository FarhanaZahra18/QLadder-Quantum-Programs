"""L2-07 All four Bell states (Cirq).

|x y> -> H(0) -> CNOT(0,1):  00 Phi+, 01 Psi+, 10 Phi-, 11 Psi-.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)
PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("psi_minus"))
    for n in PREP:
        print(f"{n:<10} sv={statevector(n)}  Z counts={sample(n)}  X counts={sample(n, 'X')}")
