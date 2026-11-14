"""BUGGY VARIANT of L2-01 (Qiskit).

Bug: bit-order (endianness) mistake. The conversion forgets that Qiskit is little-endian and does not reverse the bitstring.
X on qubit 0 should read "10" (qubit 0 first) but reads "01".
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(b0: int = 1, b1: int = 0, h0: bool = False) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if b0:
        qc.x(0)
    if b1:
        qc.x(1)
    if h0:
        qc.h(0)
    return qc


def statevector(b0: int, b1: int, h0: bool = False) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(b0, b1, h0)).data  # index = b1*2 + b0 in Qiskit


def native_counts(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(b0, b1)
    qc.measure_all()
    return dict(StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts())


def counts_q0_first(b0: int, b1: int, shots: int = 100, seed: int | None = 42) -> dict[str, int]:
    return native_counts(b0, b1, shots, seed)  # BUG: forgot Qiskit is little-endian, must reverse

