"""L2-01 Two-qubit register and bit ordering (Qiskit).

Two qubits have 4 basis states: |00>, |01>, |10>, |11>. The state is the TENSOR PRODUCT of the qubits.
The catch: frameworks disagree on how to write them.
    Qiskit (little-endian): qubit 0 is the RIGHTMOST bit.   X on qubit 0 -> "01"
    PennyLane / Cirq (big-endian): qubit 0 is the LEFTMOST bit.   X on qubit 0 -> "10"
`counts_q0_first` converts to one common convention (qubit 0 written first, on the left).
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
    return {k[::-1]: v for k, v in native_counts(b0, b1, shots, seed).items()}  # reverse: qubit 0 to the left


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit(1, 0).draw())
    print("X on qubit 0 only:")
    print("  native Qiskit bitstring:", native_counts(1, 0), "  <- qubit 0 is on the RIGHT")
    print("  qubit-0-first          :", counts_q0_first(1, 0))
    print("  statevector            :", statevector(1, 0), " (index 1 = |q1 q0> = |01>)")
    print("H on qubit 0 only, statevector:", statevector(0, 0, h0=True))
