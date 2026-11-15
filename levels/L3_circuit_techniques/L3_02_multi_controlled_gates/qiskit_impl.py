"""L3-02 Multi-controlled gates (Qiskit).

A multi-controlled X flips the target only when the controls match a PATTERN.
  * Default pattern: all 1s  (Toffoli is the 2-control case, L2-05)
  * Any pattern, e.g. "101": fire when q0 = 1, q1 = 0, q2 = 1  ("open" controls fire on 0)
Grover's oracle (L4) marks one item exactly like this.
Patterns here are written qubit-0-first.

!! Qiskit's ctrl_state string is little-endian: the RIGHTMOST character is the FIRST control.
   So pattern "110" (q0 q1 q2) must be passed as ctrl_state="011".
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
    gate = XGate().control(n, ctrl_state=pattern[::-1])  # reverse: Qiskit reads ctrl_state right-to-left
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


if __name__ == "__main__":
    print(build_circuit("101", "101").draw())
    print("3 controls, all-ones pattern fires on:", fires_on(3))
    print("3 controls, pattern 101 fires on:     ", fires_on(3, "101"))
    print("4 controls, pattern 0110 fires on:    ", fires_on(4, "0110"))
    print("CNOT cost on hardware:", {f"{n} controls": cnot_cost(n) for n in (2, 3, 4, 5)})
