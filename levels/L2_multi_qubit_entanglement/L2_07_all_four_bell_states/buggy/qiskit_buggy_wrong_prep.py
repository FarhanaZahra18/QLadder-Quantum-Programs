"""BUGGY VARIANT of L2-07 (Qiskit).

Bug: wrong preparation flags for Phi-: (0, 1) instead of (1, 0), i.e. X on the wrong qubit.
"phi_minus" actually produces Psi+: the qubits disagree instead of agreeing, and the sign is +.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (0, 1), "psi_minus": (1, 1)}  # BUG: phi_minus needs (1, 0)


def build_circuit(name: str = "psi_minus") -> QuantumCircuit:
    x, y = PREP[name]
    qc = QuantumCircuit(2)
    if x:
        qc.x(0)   # x = 1 gives the minus sign
    if y:
        qc.x(1)   # y = 1 makes the qubits disagree
    qc.barrier()
    qc.h(0)
    qc.cx(0, 1)
    return qc


def statevector(name: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(name)).reverse_qargs().data


def sample(name: str, basis: str = "Z", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(name)
    if basis == "X":
        qc.h([0, 1])  # measure both qubits in the X basis (L1-12)
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}

