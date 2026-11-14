"""BUGGY VARIANT of L1-07 (Qiskit).

Bug: S-dagger is implemented as S (forgot the inverse / dagger).
Sdg|1> should be -i|1> but gives +i|1>. Probabilities are identical, so counts can't catch it.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {"S": QuantumCircuit.s, "Sdg": QuantumCircuit.s,  # BUG: should be QuantumCircuit.sdg
          "T": QuantumCircuit.t, "Tdg": QuantumCircuit.tdg}


def build_circuit(gate: str = "S", start: str = "+") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    if start == "1":
        qc.x(0)
    elif start == "+":
        qc.h(0)
    qc.barrier()
    GATES[gate](qc, 0)
    return qc


def apply(gate: str, start: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(gate, start)).data


def probabilities(gate: str, start: str) -> np.ndarray:
    return np.abs(apply(gate, start)) ** 2

