"""BUGGY VARIANT of L2-14 (Cirq).

Bug: Alice's encoding table is swapped (X for m0, Z for m1).
"00" and "11" still arrive correctly, but "01" arrives as "10" and vice versa.
"""
import cirq

Q = cirq.LineQubit.range(2)
MESSAGES = ["00", "01", "10", "11"]


def build_circuit(message: str = "11") -> cirq.Circuit:
    m0, m1 = int(message[0]), int(message[1])
    a, b = Q
    encode = ([cirq.X(a)] if m0 else []) + ([cirq.Z(a)] if m1 else [])   # BUG: encoding table swapped
    return cirq.Circuit(cirq.H(a), cirq.CNOT(a, b), *encode,
                        cirq.CNOT(a, b), cirq.H(a), cirq.measure(a, b, key="m"))


def send(message: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(message), repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def receive_once(message: str, seed: int | None = None) -> str:
    (bits,) = send(message, shots=1, seed=seed)
    return bits

