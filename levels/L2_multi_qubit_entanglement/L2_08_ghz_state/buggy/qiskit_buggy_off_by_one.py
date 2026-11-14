"""BUGGY VARIANT of L2-08 (Qiskit).

Bug: off-by-one in the CNOT loop: range(n - 2) instead of range(n - 1).
The last qubit is never linked, so it stays |0>. For n = 3 you get 000 and 110, not 000 and 111.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(n: int = 3) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(0)
    for i in range(n - 2):   # BUG: off-by-one, should be range(n - 1)
        qc.cx(i, i + 1)
    return qc


def statevector(n: int = 3) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(n)).reverse_qargs().data


def sample(n: int = 3, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(n)
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}

