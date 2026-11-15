"""L4-05 BUGGY (cirq): diffusion_missing_h.

The diffusion forgets its H layers, so nothing is amplified: every outcome stays at 25%.
Weak checks pass: "P(marked) >= 1/4" (as good as chance), and "marked is the most likely"
for w = 00, because argmax breaks the four-way tie by picking index 0.
"""
import cirq
import numpy as np

Q = cirq.LineQubit.range(2)


def oracle(w: str):
    xs = [cirq.X(Q[i]) for i, b in enumerate(w) if b == "0"]
    return xs + [cirq.CZ(*Q)] + xs


def diffusion():
    return [cirq.X.on_each(*Q),   # BUG: H layers missing; reflects about |00>, not about the mean
            cirq.CZ(*Q),
            cirq.X.on_each(*Q)]


def build_circuit(w: str = "10", iterations: int = 1) -> cirq.Circuit:
    ops = [cirq.H.on_each(*Q)]
    for _ in range(iterations):
        ops += oracle(w) + diffusion()
    return cirq.Circuit(ops)


def probabilities(w: str, iterations: int = 1) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(w, iterations), qubit_order=Q).final_state_vector
    return np.abs(sv) ** 2


def p_success(w: str, iterations: int = 1) -> float:
    return float(probabilities(w, iterations)[int(w, 2)])


def most_likely(w: str, iterations: int = 1) -> str:
    return format(int(np.argmax(probabilities(w, iterations))), "02b")


def counts(w: str, shots: int = 1000, seed: int = 42) -> dict[str, int]:
    c = build_circuit(w) + cirq.Circuit(cirq.measure(*Q, key="m"))
    rows = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    out: dict[str, int] = {}
    for r in rows:
        k = "".join(str(int(b)) for b in r)
        out[k] = out.get(k, 0) + 1
    return out
