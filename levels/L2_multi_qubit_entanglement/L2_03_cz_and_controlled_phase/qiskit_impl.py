"""L2-03 CZ and controlled phase (Qiskit).

CZ multiplies |11> by -1 and leaves |00>, |01>, |10> alone. CP(phi) multiplies |11> by e^(i*phi).
Two key facts:
  1. CZ is SYMMETRIC: CZ(0,1) = CZ(1,0). Neither qubit is really "the control".
  2. H on the target, CZ, H on the target = CNOT.
Matrices below use qubit-0-first order (Qiskit's own order is reversed, so we call reverse_qargs()).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator


def build_circuit(gate: str = "cnot_from_cz", control: int = 0, target: int = 1, phi: float = np.pi) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if gate == "cz":
        qc.cz(control, target)
    elif gate == "cp":
        qc.cp(phi, control, target)
    elif gate == "cnot_from_cz":
        qc.h(target)            # H on target...
        qc.cz(control, target)  # ...CZ...
        qc.h(target)            # ...H on target  =  CNOT
    elif gate == "cnot":
        qc.cx(control, target)
    return qc


def unitary(gate: str, control: int = 0, target: int = 1, phi: float = np.pi) -> np.ndarray:
    return Operator(build_circuit(gate, control, target, phi)).reverse_qargs().data  # qubit-0-first


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("CZ diagonal (|00>,|01>,|10>,|11>):", np.diag(unitary("cz")))
    print("CZ(0,1) == CZ(1,0)?", np.allclose(unitary("cz", 0, 1), unitary("cz", 1, 0)))
    print("CP(pi/2) diagonal:", np.diag(unitary("cp", phi=np.pi / 2)))
    print(build_circuit("cnot_from_cz").draw())
    print("H-CZ-H equals CNOT?", np.allclose(unitary("cnot_from_cz"), unitary("cnot")))
