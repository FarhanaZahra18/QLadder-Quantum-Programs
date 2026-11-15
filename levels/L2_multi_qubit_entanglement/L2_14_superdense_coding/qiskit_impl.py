"""L2-14 Superdense coding (Qiskit).

Alice and Bob share a Bell pair (Alice: qubit 0, Bob: qubit 1).
Alice encodes a 2-bit message m0 m1 by acting ONLY on her qubit:
    m1 = 1 -> X      m0 = 1 -> Z        ("00": nothing, "01": X, "10": Z, "11": X then Z)
She sends her ONE qubit to Bob. Bob does a Bell measurement (L2-10) and reads both bits.
2 classical bits with 1 qubit: possible only because of the shared entanglement.
Results are qubit-0-first, so Bob reads the message directly.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

MESSAGES = ["00", "01", "10", "11"]


def build_circuit(message: str = "11") -> QuantumCircuit:
    m0, m1 = int(message[0]), int(message[1])
    qc = QuantumCircuit(2)
    qc.h(0)              # shared Bell pair |Phi+>
    qc.cx(0, 1)
    qc.barrier()
    if m1:
        qc.x(0)          # Alice encodes on her qubit only
    if m0:
        qc.z(0)
    qc.barrier()         # ...Alice sends qubit 0 to Bob...
    qc.cx(0, 1)          # Bob: Bell measurement
    qc.h(0)
    qc.measure_all()
    return qc


def send(message: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    counts = StatevectorSampler(seed=seed).run([build_circuit(message)], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}  # qubit-0-first = m0 m1


def receive_once(message: str, seed: int | None = None) -> str:
    (bits,) = send(message, shots=1, seed=seed)
    return bits


if __name__ == "__main__":
    print(build_circuit("11").draw())
    for m in MESSAGES:
        print(f"Alice sends {m} -> Bob receives {send(m)}")
