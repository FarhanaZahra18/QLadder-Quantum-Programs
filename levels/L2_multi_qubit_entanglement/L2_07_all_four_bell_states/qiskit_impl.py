"""L2-07 All four Bell states (Qiskit).

Start from |x y>, then H on qubit 0 and CNOT(0 -> 1):
    x y = 0 0  ->  Phi+ = (|00> + |11>)/sqrt(2)    qubits agree
    x y = 0 1  ->  Psi+ = (|01> + |10>)/sqrt(2)    qubits disagree
    x y = 1 0  ->  Phi- = (|00> - |11>)/sqrt(2)    agree, minus sign
    x y = 1 1  ->  Psi- = (|01> - |10>)/sqrt(2)    disagree, minus sign
The +/- sign is invisible in normal (Z) counts, but shows up when measuring both qubits in the X basis.
All states and counts are qubit-0-first.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("psi_minus").draw())
    for n in PREP:
        print(f"{n:<10} sv={statevector(n)}  Z counts={sample(n)}  X counts={sample(n, 'X')}")
