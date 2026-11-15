"""L3-02 BUGGY (qiskit): wrong_control_order.

The control pattern is applied in the wrong qubit order, so the gate fires on the
REVERSED bitstring. Palindromes (111, 101, 0110) hide the bug; 110 reveals it.
"""
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Statevector


def build_circuit(control_bits: str = "101", pattern: str | None = "101") -> QuantumCircuit:
    n = len(control_bits)
    pattern = pattern or "1" * n
    qc = QuantumCircuit(n + 1)                      # qubits 0..n-1 controls, qubit n target
    for i, b in enumerate(control_bits):
        if b == "1":
            qc.x(i)
    qc.barrier()
    gate = XGate().control(n, ctrl_state=pattern)  # BUG: pattern not reversed; Qiskit reads ctrl_state right-to-left
    qc.append(gate, list(range(n + 1)))
    return qc


def mcx_output(control_bits: str, pattern: str | None = None) -> int:
    """Target bit after the gate (target starts at 0)."""
    n = len(control_bits)
    return round(Statevector.from_instruction(build_circuit(control_bits, pattern)).probabilities([n])[1])


def fires_on(n: int, pattern: str | None = None) -> list[str]:
    inputs = [format(k, f"0{n}b") for k in range(2 ** n)]
    return [b for b in inputs if mcx_output(b, pattern)]


def cnot_cost(n: int) -> int:
    """CNOTs needed on hardware for an n-control X (no spare qubits)."""
    qc = QuantumCircuit(n + 1)
    qc.mcx(list(range(n)), n)
    return transpile(qc, basis_gates=["cx", "u"], optimization_level=3).count_ops().get("cx", 0)
