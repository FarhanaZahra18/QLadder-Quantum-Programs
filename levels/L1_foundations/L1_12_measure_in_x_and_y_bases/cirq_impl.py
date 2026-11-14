"""L1-12 Measuring in the X and Y bases (Cirq).

Rotate the axis onto Z, then measure:  X basis: H,  Y basis: S-dagger then H.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H],
        "+i": [cirq.H, cirq.S], "-i": [cirq.H, cirq.S**-1]}
BASIS_CHANGE = {"Z": [], "X": [cirq.H], "Y": [cirq.S**-1, cirq.H]}


def build_circuit(state: str = "+", basis: str = "X") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q) for g in PREP[state]], *[g(Q) for g in BASIS_CHANGE[basis]], cirq.I(Q))


def p0(state: str, basis: str) -> float:
    return float(abs(cirq.Simulator().simulate(build_circuit(state, basis)).final_state_vector[0]) ** 2)


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit(state, basis) + cirq.measure(Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


if __name__ == "__main__":
    print(build_circuit("+i", "Y"))
    print("P(outcome 0)    Z-basis  X-basis  Y-basis")
    for s in PREP:
        print(f"  |{s:<2}>         " + "  ".join(f"{p0(s, b):>7.2f}" for b in "ZXY"))
    print("\n|+> vs |-> in Z basis:", measure("+", "Z"), measure("-", "Z"), " (look the same)")
    print("|+> vs |-> in X basis:", measure("+", "X"), measure("-", "X"), " (clearly different)")
