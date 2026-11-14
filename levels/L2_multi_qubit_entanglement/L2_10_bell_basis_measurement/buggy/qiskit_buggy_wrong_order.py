"""BUGGY VARIANT of L2-10 (Qiskit).

Bug: H and CNOT applied in the wrong order. To undo "H then CNOT" you must do "CNOT then H".
The result is no longer a single definite bitstring, so one shot can't identify the state.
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
    qc.h(0)       # BUG: wrong order, must undo the CNOT first
    qc.cx(0, 1)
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

