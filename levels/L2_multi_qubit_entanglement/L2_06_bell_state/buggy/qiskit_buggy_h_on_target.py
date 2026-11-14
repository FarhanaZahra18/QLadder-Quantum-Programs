"""BUGGY VARIANT of L2-06 (Qiskit).

Bug: H is applied to the TARGET (qubit 1) instead of the control (qubit 0).
The control stays |0>, so the CNOT never fires: result is |0>|+>, NOT entangled.
Counts show 00 and 01 (qubit 0 first), each ~50%.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(1)       # BUG: H should be on the control, qubit 0
    qc.cx(0, 1)   # copy its value onto qubit 1 -> entangled
    return qc


def statevector() -> np.ndarray:
    return Statevector.from_instruction(build_circuit()).reverse_qargs().data


def sample(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit()
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}


def concurrence(sv: np.ndarray) -> float:
    """Entanglement of a 2-qubit pure state a|00>+b|01>+c|10>+d|11>: 2|ad - bc|.
    0 = not entangled (a product state), 1 = maximally entangled."""
    a, b, c, d = sv
    return float(2 * abs(a * d - b * c))

