"""L5-09 BUGGY (qiskit): eigenvalue_not_inverted.

The ancilla rotation uses sin = lambda / 3 instead of C / lambda, so the kept state is A b (normalised),
not A^-1 b. For this A, A^-1 is Z A Z / det, so |A b| and |A^-1 b| have the same probabilities
whenever b is |0>, |1> or an eigenvector of A. The signs, P(ancilla = 1) or a general b reveal it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ANC, CLOCK, X = 0, [1, 2], 3
NC = common.N_CLOCK


def inverse_qft(qc, wires):
    n = len(wires)
    for i in range(n // 2):
        qc.swap(wires[i], wires[n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), wires[k], wires[j])
        qc.h(wires[j])


def phase_estimation() -> QuantumCircuit:
    qc = QuantumCircuit(4, name="QPE")
    qc.h(CLOCK)
    for j, c in enumerate(CLOCK):
        tp = common.T_EVOL * 2 ** (NC - 1 - j)
        qc.p(1.5 * tp, c)              # e^{1.5 i t p}, kicked back onto the control
        qc.crx(-tp, c, X)              # e^{0.5 i t p X}
    inverse_qft(qc, CLOCK)
    return qc


def eigenvalue_rotation(qc):
    for m in range(1, 2 ** NC):
        theta = 2 * np.arcsin(m / (2 ** NC - 1))          # BUG: rotation grows with lambda, so the circuit computes A b, not A^-1 b
        ctrl = int(format(m, f"0{NC}b")[::-1], 2)          # Qiskit reads ctrl_state little-endian
        qc.append(RYGate(theta).control(NC, ctrl_state=ctrl, annotated=True), CLOCK + [ANC])


def build_circuit(theta: float = 0.0) -> QuantumCircuit:
    qpe = phase_estimation()
    qc = QuantumCircuit(4)
    qc.ry(theta, X)
    qc.compose(qpe, inplace=True)
    qc.barrier()
    eigenvalue_rotation(qc)
    qc.barrier()
    qc.compose(qpe.inverse(), inplace=True)
    return qc


def state(theta: float) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(theta)).reverse_qargs().data


def eigen_probs(theta: float) -> np.ndarray:
    """P(clock = m) right after phase estimation: weight of b on each eigenvalue."""
    qc = QuantumCircuit(4)
    qc.ry(theta, X)
    qc.compose(phase_estimation(), inplace=True)
    return Statevector.from_instruction(qc).probabilities(CLOCK[::-1])


def solve(theta: float):
    """(P(ancilla = 1), normalised x, leftover clock weight)."""
    return common.postselect(state(theta))


def solution_probs(theta: float) -> np.ndarray:
    return np.abs(solve(theta)[1]) ** 2

