"""L3-03 Uncomputation (Qiskit).

Compute -> copy -> uncompute.
  q0, q1 : inputs          q2 : ancilla (scratch)          q3 : output
  1. compute   Toffoli(q0, q1 -> q2)   ancilla = x0 AND x1
  2. copy      CNOT(q2 -> q3)          output  = x0 AND x1
  3. uncompute Toffoli(q0, q1 -> q2)   ancilla back to |0>

Skip step 3 and the output is STILL correct, but the ancilla is left holding
"garbage" that is entangled with the inputs. On superposition inputs that garbage
destroys interference (purity < 1). Grover and phase estimation (L4, L5) need clean ancillas.
Inputs: '0', '1' or '+' per input qubit, qubit-0-first.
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
        qc.ccx(0, 1, 2)      # uncompute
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


if __name__ == "__main__":
    print(build_circuit("++").draw())
    print("input | uncompute | output P(1) | ancilla P(1) | purity kept")
    for x in ("00", "01", "10", "11", "++", "1+"):
        for u in (True, False):
            print(f"{x:>5} | {str(u):>9} | {output_p1(x, u):11.2f} | {ancilla_p1(x, u):12.2f} | {kept_purity(x, u):.3f}")
