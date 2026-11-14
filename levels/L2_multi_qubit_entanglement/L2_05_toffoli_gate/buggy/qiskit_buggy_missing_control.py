"""BUGGY VARIANT of L2-05 (Qiskit).

Bug: one control is missing, so it's a CNOT from qubit 0, not a Toffoli.
The target flips whenever q0 = 1, so "1 AND 0" wrongly gives 1.
"""
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector


def build_circuit(b0: int = 1, b1: int = 1, b2: int = 0) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    for q, b in enumerate((b0, b1, b2)):
        if b:
            qc.x(q)
    qc.barrier()
    qc.cx(0, 2)  # BUG: second control missing, should be qc.ccx(0, 1, 2)
    return qc


def toffoli_output(b0: int, b1: int, b2: int) -> str:
    probs = Statevector.from_instruction(build_circuit(b0, b1, b2)).probabilities_dict()
    (key,) = [k for k, p in probs.items() if p > 0.5]
    return key[::-1]  # qubit 0 first


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])  # target starts at 0 -> ends at a AND b
