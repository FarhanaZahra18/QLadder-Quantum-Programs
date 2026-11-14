"""L2-02 CNOT truth table (Qiskit).

CNOT (controlled-NOT) flips the TARGET qubit only if the CONTROL qubit is 1.
It's the quantum version of XOR: target -> target XOR control.
All bitstrings are written qubit 0 first (see L2-01). Qiskit's own order is reversed, so we convert.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(b0: int = 1, b1: int = 0, control: int = 0, target: int = 1) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if b0:
        qc.x(0)
    if b1:
        qc.x(1)
    qc.barrier()
    qc.cx(control, target)  # Qiskit: qc.cx(control, target)
    return qc


def cnot_output(b0: int, b1: int, control: int = 0, target: int = 1) -> str:
    """Output basis state, written qubit 0 first."""
    probs = Statevector.from_instruction(build_circuit(b0, b1, control, target)).probabilities_dict()
    (key, _), = [(k, p) for k, p in probs.items() if p > 0.5]
    return key[::-1]  # Qiskit key is qubit 0 on the right: reverse it


def sample(b0: int, b1: int, control: int = 0, target: int = 1, shots: int = 100) -> dict[str, int]:
    qc = build_circuit(b0, b1, control, target)
    qc.measure_all()
    counts = StatevectorSampler(seed=42).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}


def truth_table(control: int = 0, target: int = 1) -> dict[str, str]:
    return {f"{b0}{b1}": cnot_output(b0, b1, control, target) for b0 in (0, 1) for b1 in (0, 1)}


if __name__ == "__main__":
    print(build_circuit(1, 0).draw())
    print("Input q0q1 -> output, CNOT(control=0, target=1):", truth_table(0, 1))
    print("Input q0q1 -> output, CNOT(control=1, target=0):", truth_table(1, 0))
    print("Sampled, input 10:", sample(1, 0))
