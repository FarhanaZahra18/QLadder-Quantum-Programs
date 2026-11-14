"""L2-08 GHZ state (Qiskit).

GHZ = (|00...0> + |11...1>) / sqrt(2): n qubits, all entangled, all agreeing.
Build: H on qubit 0, then a CNOT chain 0->1, 1->2, ..., (n-2)->(n-1).
Measure any one qubit and you instantly know all the others.
Counts are qubit-0-first.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(n: int = 3) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(0)
    for i in range(n - 1):   # n-1 CNOTs link all n qubits
        qc.cx(i, i + 1)
    return qc


def statevector(n: int = 3) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(n)).reverse_qargs().data


def sample(n: int = 3, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(n)
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}


if __name__ == "__main__":
    print(build_circuit(3).draw())
    for n in (3, 5):
        print(f"GHZ-{n} counts:", sample(n), "  <- only all-0 or all-1")
