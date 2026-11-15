"""BUGGY VARIANT of L2-14 (Qiskit).

Bug: Alice's encoding table is swapped (X for m0, Z for m1).
"00" and "11" still arrive correctly, but "01" arrives as "10" and vice versa.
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
    if m0:
        qc.x(0)          # BUG: encoding table swapped, X should follow m1
    if m1:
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

