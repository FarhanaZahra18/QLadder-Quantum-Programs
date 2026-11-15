"""L3-06 Custom unitary (Qiskit).

Any unitary matrix can be used directly as a gate: qc.unitary(U, qubits).
!! Qiskit reads U LITTLE-ENDIAN: the FIRST qubit in the list is the LEAST significant bit.
   A qubit-0-first (textbook) matrix must therefore be placed on the qubits in REVERSE order:
   qc.unitary(U, [1, 0]) for 2 qubits.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def add_custom(qc: QuantumCircuit, U, qubits, label="U"):
    U = common.require_unitary(U)
    qc.unitary(U, list(reversed(qubits)), label=label)   # reverse: Qiskit is little-endian


def build_circuit(U=common.CV, input_bits: str = "10") -> QuantumCircuit:
    n = int(np.log2(len(U)))
    qc = QuantumCircuit(n)
    for i, b in enumerate(input_bits):
        if b == "1":
            qc.x(i)
    qc.barrier()
    add_custom(qc, U, list(range(n)), label="CV")
    return qc


def circuit_matrix(U):
    """Matrix of the custom-gate circuit, converted to qubit-0-first."""
    n = int(np.log2(len(U)))
    qc = QuantumCircuit(n)
    add_custom(qc, U, list(range(n)))
    return Operator(qc).reverse_qargs().data


def probs(U, input_bits: str):
    """Output probabilities, qubit-0-first order."""
    sv = Statevector.from_instruction(build_circuit(U, input_bits))
    return sv.reverse_qargs().probabilities()


if __name__ == "__main__":
    print(build_circuit().draw())
    V = np.asarray(common.SQRT_X)
    print("V @ V == X:", np.allclose(V @ V, [[0, 1], [1, 0]]))
    for name, U in (("CV", common.CV), ("iSWAP", common.ISWAP), ("random", common.random_unitary(2))):
        print(f"{name:6} circuit matrix == U: {np.allclose(circuit_matrix(U), U)}")
    for x in ("00", "01", "10", "11"):
        print(f"CV on |{x}>: probabilities {np.round(probs(common.CV, x), 3)}")
    try:
        add_custom(QuantumCircuit(1), common.NOT_UNITARY, [0])
    except ValueError as e:
        print("non-unitary matrix rejected:", e)
