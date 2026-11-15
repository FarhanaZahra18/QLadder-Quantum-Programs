"""L2-14 Superdense coding (Cirq).

Shared Bell pair; Alice applies X (if m1) and Z (if m0) to her qubit; Bob does a Bell measurement.
"""
import cirq

Q = cirq.LineQubit.range(2)
MESSAGES = ["00", "01", "10", "11"]


def build_circuit(message: str = "11") -> cirq.Circuit:
    m0, m1 = int(message[0]), int(message[1])
    a, b = Q
    encode = ([cirq.X(a)] if m1 else []) + ([cirq.Z(a)] if m0 else [])   # Alice encodes on her qubit only
    return cirq.Circuit(cirq.H(a), cirq.CNOT(a, b), *encode,
                        cirq.CNOT(a, b), cirq.H(a), cirq.measure(a, b, key="m"))


def send(message: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(message), repetitions=shots).histogram(key="m")
    return {format(k, "02b"): v for k, v in hist.items()}


def receive_once(message: str, seed: int | None = None) -> str:
    (bits,) = send(message, shots=1, seed=seed)
    return bits


if __name__ == "__main__":
    print(build_circuit("11"))
    for m in MESSAGES:
        print(f"Alice sends {m} -> Bob receives {send(m)}")
