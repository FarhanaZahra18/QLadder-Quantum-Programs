"""L3-03 BUGGY (qiskit): missing_uncompute.

The uncompute Toffoli is forgotten. The OUTPUT is still correct for every input,
so output-only tests pass. Only the ancilla (input 11) or purity (superposition input) reveals it.
"""
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace


def build_circuit(inputs: str = "++", uncompute: bool = True) -> QuantumCircuit:
    qc = QuantumCircuit(4)
    for i, s in enumerate(inputs):
        if s == "1":
            qc.x(i)
        elif s == "+":
            qc.h(i)
    qc.barrier()
    qc.ccx(0, 1, 2)          # compute
    qc.cx(2, 3)              # copy
    if uncompute:
        pass  # BUG: uncompute step forgotten; ancilla keeps x0 AND x1
    return qc


def _state(inputs, uncompute):
    return Statevector.from_instruction(build_circuit(inputs, uncompute))


def output_p1(inputs: str, uncompute: bool = True) -> float:
    return float(_state(inputs, uncompute).probabilities([3])[1])


def ancilla_p1(inputs: str, uncompute: bool = True) -> float:
    return float(_state(inputs, uncompute).probabilities([2])[1])


def kept_purity(inputs: str, uncompute: bool = True) -> float:
    """Purity Tr(rho^2) of inputs + output once the ancilla is thrown away. 1 = clean."""
    rho = partial_trace(_state(inputs, uncompute), [2])   # Qiskit: list the qubits to REMOVE
    return float(rho.purity().real)
