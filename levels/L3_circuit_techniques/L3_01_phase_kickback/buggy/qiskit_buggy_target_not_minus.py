"""BUGGY VARIANT of L3-01 (Qiskit).

Bug: the target meant to be |-> is prepared as |+> (the X before H is missing).
|+> is also an eigenstate of X, but with eigenvalue +1, so NO phase is kicked back: the control stays |+>.
No error, no crash: the kickback silently doesn't happen.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

TARGET_PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["h"]}  # BUG: forgot X; this makes |+>, not |->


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

