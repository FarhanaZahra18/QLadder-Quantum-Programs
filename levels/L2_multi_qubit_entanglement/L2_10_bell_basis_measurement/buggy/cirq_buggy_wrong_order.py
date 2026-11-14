"""BUGGY VARIANT of L2-10 (Cirq).

Bug: H and CNOT applied in the wrong order. To undo "H then CNOT" you must do "CNOT then H".
The result is no longer a single definite bitstring, so one shot can't identify the state.
"""
import cirq

Q = cirq.LineQubit.range(2)
PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}
DECODE = {"00": "phi_plus", "01": "psi_plus", "10": "phi_minus", "11": "psi_minus"}


def build_circuit(name: str = "psi_minus") -> cirq.Circuit:
    x, y = PREP[name]
    prep = ([cirq.X(Q[0])] if x else []) + ([cirq.X(Q[1])] if y else []) + [cirq.H(Q[0]), cirq.CNOT(*Q)]
    bell_meas = [cirq.H(Q[0]), cirq.CNOT(*Q)]  # BUG: wrong order, must undo the CNOT first
    return cirq.Circuit(*prep, *bell_meas, cirq.measure(*Q, key="m"))


def measure(name: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(name), repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def identify(name: str, seed: int | None = None) -> str:
    (bits,) = measure(name, shots=1, seed=seed)
    return DECODE[bits]

