"""L3-01 Phase kickback (Qiskit).

A controlled gate normally changes the TARGET. But if the target is an EIGENSTATE of the gate,
the target is left alone and the gate's phase is "kicked back" onto the CONTROL.
  1. CNOT with target |->:  |->  is an eigenstate of X with eigenvalue -1, so
         |+>|->  --CNOT-->  |->|->        (control flipped from |+> to |->, target unchanged)
  2. Controlled-P(phi) with target |1> (eigenvalue e^(i*phi)):
         control |+>  ->  (|0> + e^(i*phi)|1>)/sqrt(2);   then H on the control gives P(1) = sin^2(phi/2)
Qubit 0 = control, qubit 1 = target. States are qubit-0-first.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

TARGET_PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["x", "h"]}


def build_circuit(target: str = "-") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)                          # control in |+>
    for g in TARGET_PREP[target]:
        getattr(qc, g)(1)            # prepare the target
    qc.barrier()
    qc.cx(0, 1)
    return qc


def cnot_state(target: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(target)).reverse_qargs().data


def control_flipped(target: str) -> float:
    """P(control reads 1 in the X basis) after the CNOT: 0 = still |+>, 1 = kicked to |->."""
    qc = build_circuit(target)
    qc.h(0)
    return float(Statevector.from_instruction(qc).probabilities([0])[1])


def phase_kick(phi: float) -> float:
    """Controlled-P(phi) on target |1>, then H on the control: returns P(control = 1) = sin^2(phi/2)."""
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.x(1)            # target |1>: eigenstate of P(phi) with eigenvalue e^(i*phi)
    qc.cp(phi, 0, 1)
    qc.h(0)
    return float(Statevector.from_instruction(qc).probabilities([0])[1])


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit("-").draw())
    for t in TARGET_PREP:
        print(f"target |{t}>:  control flipped to |-> with probability {control_flipped(t):.2f}")
    print("state after CNOT with target |->:", cnot_state("-"), " = |->|->")
    for phi in (0, np.pi / 2, np.pi):
        print(f"controlled-P({phi:.2f}) on |1>: control reads 1 after H with P = {phase_kick(phi):.2f}")
