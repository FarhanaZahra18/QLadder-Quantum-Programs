"""L1-07 Phase gates S and T (Qiskit).

S and T leave |0> alone and multiply |1> by a phase:
  S:  |1> -> i|1>             (90 degree turn,  S = sqrt(Z))
  T:  |1> -> e^(i*pi/4)|1>    (45 degree turn,  T = sqrt(S))
S-dagger and T-dagger turn the other way. Counts never change: phase is invisible to measurement.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {"S": QuantumCircuit.s, "Sdg": QuantumCircuit.sdg, "T": QuantumCircuit.t, "Tdg": QuantumCircuit.tdg}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g:>3}|{s}> = {apply(g, s)}   probabilities {probabilities(g, s)}")
