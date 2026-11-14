"""BUGGY VARIANT of L1-06 (Qiskit).

Bug: "X" is mapped to the Z gate (a typo in the lookup table).
Z|0> = |0>, so "X|0>" wrongly stays |0> instead of becoming |1>.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {"X": QuantumCircuit.z,  # BUG: X mapped to the Z gate
          "Y": QuantumCircuit.y, "Z": QuantumCircuit.z}


def build_circuit(gate: str = "X", start: str = "0") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    if start == "1":
        qc.x(0)            # prepare |1>
    elif start == "+":
        qc.h(0)            # prepare |+>
    qc.barrier()           # visual separator: preparation | gate under study
    GATES[gate](qc, 0)     # apply the Pauli gate
    return qc


def apply(gate: str, start: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(gate, start)).data

