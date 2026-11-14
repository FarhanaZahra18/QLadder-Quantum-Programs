"""BUGGY VARIANT of L1-12 (Qiskit).

Bug: the Y-basis rotation forgets S-dagger and only applies H (that's the X basis!).
|+i> should give "0" every time in the Y basis, but gives 50/50.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["x", "h"], "+i": ["h", "s"], "-i": ["h", "sdg"]}
BASIS_CHANGE = {"Z": [], "X": ["h"], "Y": ["h"]}  # BUG: forgot S-dagger, should be ["sdg", "h"]


def build_circuit(state: str = "+", basis: str = "X") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for g in PREP[state]:
        getattr(qc, g)(0)
    qc.barrier()                    # preparation | measurement basis
    for g in BASIS_CHANGE[basis]:
        getattr(qc, g)(0)           # rotate the chosen axis onto Z
    return qc


def p0(state: str, basis: str) -> float:
    """Exact probability of outcome "0" (the + direction of that axis)."""
    return float(abs(Statevector.from_instruction(build_circuit(state, basis)).data[0]) ** 2)


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(state, basis)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())

