"""L2-04 SWAP gate (Qiskit).

SWAP exchanges the states of two qubits: |01> <-> |10>, and moves ANY state (even a superposition).
It can be built from 3 CNOTs with alternating direction: CNOT(0->1), CNOT(1->0), CNOT(0->1).
Real chips often lack a native SWAP, so compilers insert exactly these 3 CNOTs (see L7 routing).
Matrices and states are qubit-0-first (reverse_qargs() undoes Qiskit's little-endian order).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector


def build_circuit(gate: str = "swap_from_cnots") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if gate == "swap":
        qc.swap(0, 1)
    elif gate == "swap_from_cnots":
        qc.cx(0, 1)
        qc.cx(1, 0)  # middle CNOT points the OTHER way
        qc.cx(0, 1)
    return qc


def unitary(gate: str) -> np.ndarray:
    return Operator(build_circuit(gate)).reverse_qargs().data


def move_plus_state(gate: str = "swap") -> np.ndarray:
    """Put |+> on qubit 0, |0> on qubit 1, then SWAP. Returns the state (qubit-0-first)."""
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.compose(build_circuit(gate), inplace=True)
    return Statevector.from_instruction(qc).reverse_qargs().data


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("swap_from_cnots").draw())
    print("SWAP matrix (qubit 0 first):\n", unitary("swap").real)
    print("3 CNOTs == SWAP?", np.allclose(unitary("swap_from_cnots"), unitary("swap")))
    print("|+>|0> after SWAP:", move_plus_state(), "  = |0>|+>")
