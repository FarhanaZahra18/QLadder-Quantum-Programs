"""L2-06 Bell state |Phi+> (Qiskit).

H on qubit 0, then CNOT(0 -> 1) gives  |Phi+> = (|00> + |11>) / sqrt(2).
Each qubit alone is a fair coin, but the two ALWAYS agree: you only ever see 00 or 11.
This state can't be split into "a state for qubit 0" times "a state for qubit 1": it is ENTANGLED.
States and counts are qubit-0-first.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)       # qubit 0 into superposition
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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit().draw())
    sv = statevector()
    print("Statevector (|00>,|01>,|10>,|11>):", sv)
    print("Counts:", sample(), "  <- only 00 and 11: the qubits always agree")
    print("Concurrence:", round(concurrence(sv), 3), "  (1 = maximally entangled)")
