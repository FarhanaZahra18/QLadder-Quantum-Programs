"""BUGGY VARIANT of L1-05 (Qiskit).

Bug: uses the amplitudes directly as probabilities (forgot to square).
For |-> this gives [0.707, -0.707]: a "negative probability" that doesn't sum to 1.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(state: str = "plus") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)            # |0> -> |+>
    if state == "minus":
        qc.z(0)        # |+> -> |->  (flips the sign of the |1> amplitude)
    return qc


def statevector(state: str = "plus") -> np.ndarray:
    return Statevector.from_instruction(build_circuit(state)).data  # exact amplitudes


def probabilities(state: str = "plus") -> np.ndarray:
    return np.real(statevector(state))  # BUG: should be np.abs(...) ** 2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(state)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())

