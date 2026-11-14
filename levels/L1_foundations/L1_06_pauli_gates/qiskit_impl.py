"""L1-06 Pauli gates X, Y, Z (Qiskit).

X flips the bit       (|0> <-> |1>)
Z flips the sign      (|1> -> -|1>, leaves |0> alone)
Y does both, with i   (Y = iXZ)
We apply each gate to |0>, |1> and |+> and look at the exact statevector.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {"X": QuantumCircuit.x, "Y": QuantumCircuit.y, "Z": QuantumCircuit.z}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g}|{s}> = {apply(g, s)}")
