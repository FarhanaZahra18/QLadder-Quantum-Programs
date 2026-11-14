"""L2-05 Toffoli gate, CCX (Qiskit).

Toffoli flips the TARGET (qubit 2) only if BOTH controls (qubits 0 and 1) are 1:
    q2 -> q2 XOR (q0 AND q1)
With q2 starting at 0, it computes AND reversibly: the inputs are kept, so nothing is erased.
Bitstrings are written qubit 0 first.
"""
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector


def build_circuit(b0: int = 1, b1: int = 1, b2: int = 0) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    for q, b in enumerate((b0, b1, b2)):
        if b:
            qc.x(q)
    qc.barrier()
    qc.ccx(0, 1, 2)  # controls 0 and 1, target 2
    return qc


def toffoli_output(b0: int, b1: int, b2: int) -> str:
    probs = Statevector.from_instruction(build_circuit(b0, b1, b2)).probabilities_dict()
    (key,) = [k for k, p in probs.items() if p > 0.5]
    return key[::-1]  # qubit 0 first


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])  # target starts at 0 -> ends at a AND b


def cnot_count_after_compiling() -> int:
    """Real chips have no Toffoli: compile to CNOT + single-qubit gates and count CNOTs."""
    qc = QuantumCircuit(3)
    qc.ccx(0, 1, 2)
    return transpile(qc, basis_gates=["cx", "u"], optimization_level=3).count_ops().get("cx", 0)


if __name__ == "__main__":
    print(build_circuit().draw())
    print("Truth table (q0 q1 q2 -> out):", truth_table())
    print("AND:", {f"{a} AND {b}": quantum_and(a, b) for a in (0, 1) for b in (0, 1)})
    print("CNOTs needed for one Toffoli on hardware:", cnot_count_after_compiling())
