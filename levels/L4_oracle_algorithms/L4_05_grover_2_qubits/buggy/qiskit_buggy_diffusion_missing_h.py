"""L4-05 BUGGY (qiskit): diffusion_missing_h.

The diffusion forgets its H layers, so nothing is amplified: every outcome stays at 25%.
Weak checks pass: "P(marked) >= 1/4" (as good as chance), and "marked is the most likely"
for w = 00, because argmax breaks the four-way tie by picking index 0.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def oracle(qc: QuantumCircuit, w: str):
    zeros = [i for i, b in enumerate(w) if b == "0"]
    if zeros:
        qc.x(zeros)
    qc.cz(0, 1)
    if zeros:
        qc.x(zeros)


def diffusion(qc: QuantumCircuit):
    qc.x([0, 1])             # BUG: H layers missing; reflects about |00>, not about the mean
    qc.cz(0, 1)
    qc.x([0, 1])


def build_circuit(w: str = "10", iterations: int = 1) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h([0, 1])
    for _ in range(iterations):
        qc.barrier()
        oracle(qc, w)
        qc.barrier()
        diffusion(qc)
    return qc


def probabilities(w: str, iterations: int = 1) -> np.ndarray:
    """P of |00>, |01>, |10>, |11> (qubit-0-first)."""
    return Statevector.from_instruction(build_circuit(w, iterations)).reverse_qargs().probabilities()


def p_success(w: str, iterations: int = 1) -> float:
    return float(probabilities(w, iterations)[int(w, 2)])


def most_likely(w: str, iterations: int = 1) -> str:
    return format(int(np.argmax(probabilities(w, iterations))), "02b")   # ties -> first index


def counts(w: str, shots: int = 1000, seed: int = 42) -> dict[str, int]:
    qc = build_circuit(w)
    qc.measure_all()
    raw = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in raw.items()}
