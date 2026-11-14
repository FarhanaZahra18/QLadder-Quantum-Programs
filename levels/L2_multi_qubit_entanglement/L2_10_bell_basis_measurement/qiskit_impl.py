"""L2-10 Bell basis measurement (Qiskit).

Making a Bell state:     |x y>  -> H(0) -> CNOT(0,1)  -> Bell state
Measuring in Bell basis: Bell state -> CNOT(0,1) -> H(0) -> measure -> x y
Undo the preparation in REVERSE order and each Bell state maps back to one definite bitstring:
    Phi+ -> 00   Psi+ -> 01   Phi- -> 10   Psi- -> 11      (qubit-0-first)
One shot is enough to tell the four apart. Teleportation (L2-11) is built on this.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}
DECODE = {"00": "phi_plus", "01": "psi_plus", "10": "phi_minus", "11": "psi_minus"}


def prepare(name: str) -> QuantumCircuit:
    x, y = PREP[name]
    qc = QuantumCircuit(2)
    if x:
        qc.x(0)
    if y:
        qc.x(1)
    qc.h(0)
    qc.cx(0, 1)
    return qc


def bell_measurement(qc: QuantumCircuit) -> QuantumCircuit:
    qc.barrier()
    qc.cx(0, 1)   # undo the CNOT first...
    qc.h(0)       # ...then undo the H
    qc.measure_all()
    return qc


def build_circuit(name: str = "psi_minus") -> QuantumCircuit:
    return bell_measurement(prepare(name))


def measure(name: str, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    counts = StatevectorSampler(seed=seed).run([build_circuit(name)], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}


def identify(name: str, seed: int | None = None) -> str:
    (bits,) = measure(name, shots=1, seed=seed)  # a single shot
    return DECODE[bits]


if __name__ == "__main__":
    print(build_circuit("psi_minus").draw())
    for n in PREP:
        print(f"{n:<10} -> counts {measure(n)}  -> identified as {identify(n)}")
