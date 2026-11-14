"""L2-10 Bell basis measurement (Cirq).

Bell state -> CNOT(0,1) -> H(0) -> measure:  Phi+ 00, Psi+ 01, Phi- 10, Psi- 11.
"""
import cirq

Q = cirq.LineQubit.range(2)
PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}
DECODE = {"00": "phi_plus", "01": "psi_plus", "10": "phi_minus", "11": "psi_minus"}


def build_circuit(name: str = "psi_minus") -> cirq.Circuit:
    x, y = PREP[name]
    prep = ([cirq.X(Q[0])] if x else []) + ([cirq.X(Q[1])] if y else []) + [cirq.H(Q[0]), cirq.CNOT(*Q)]
    bell_meas = [cirq.CNOT(*Q), cirq.H(Q[0])]  # undo CNOT first, then H
    return cirq.Circuit(*prep, *bell_meas, cirq.measure(*Q, key="m"))


def measure(name: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(name), repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def identify(name: str, seed: int | None = None) -> str:
    (bits,) = measure(name, shots=1, seed=seed)
    return DECODE[bits]


if __name__ == "__main__":
    print(build_circuit("psi_minus"))
    for n in PREP:
        print(f"{n:<10} -> counts {measure(n)}  -> identified as {identify(n)}")
