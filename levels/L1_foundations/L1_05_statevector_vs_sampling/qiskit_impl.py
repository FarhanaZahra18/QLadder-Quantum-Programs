"""L1-05 Statevector vs sampling (Qiskit).

Two ways to look at a quantum state:
  1. Statevector: the exact amplitudes (only possible in a simulator).
  2. Sampling: measure many times and count (what real hardware gives you).
|+> = (|0> + |1>)/sqrt(2) and |-> = (|0> - |1>)/sqrt(2) have DIFFERENT statevectors
but give the SAME counts: measuring can't see the minus sign.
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
    return np.abs(statevector(state)) ** 2  # Born rule: probability = |amplitude|^2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(state)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for s in ("plus", "minus"):
        print(f"|{s}>  amplitudes: {statevector(s)}  probabilities: {probabilities(s)}  counts: {sample(s)}")
