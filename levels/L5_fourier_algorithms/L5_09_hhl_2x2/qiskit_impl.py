"""L5-09 HHL for a 2x2 system (Qiskit).

Solve A x = b for A = [[1.5, 0.5], [0.5, 1.5]] (eigenvalues 1 and 2). Steps:
  1. b -> RY(theta)|0> on q3
  2. phase estimation of U = e^{iAt} on the 2-qubit clock (q1 q2): writes each eigenvalue lambda into the clock
  3. rotate the ancilla q0 by RY(2 arcsin(C/lambda)) controlled on clock = lambda   ->  amplitude C/lambda
  4. undo phase estimation (clock back to |00>)
  5. keep the runs where the ancilla is 1: q3 now holds x = A^-1 b (normalised)
U is built from gates: e^{iAt p} = e^{1.5 i t p} e^{0.5 i t p X} = phase on the control + controlled RX(-t p).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent / "common.py")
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
        theta = 2 * np.arcsin(common.C / m)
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


if __name__ == "__main__":
    print(build_circuit(np.pi / 3).draw(fold=-1))
    print("A =", common.A.tolist(), " eigenvalues", common.EIGENVALUES, " kappa =", common.KAPPA)
    print("b = RY(theta)|0>, clock after QPE for b = |0>:", np.round(eigen_probs(0.0), 3), "(m = 1 and m = 2)")
    print("theta   | P(anc=1) | x from HHL          | x classical         | fidelity")
    for t in common.THETAS:
        p1, x, _ = solve(t)
        xc = common.classical_solution(t)
        x = (x * np.exp(-1j * np.angle(np.vdot(xc, x)))).real          # remove the global phase
        print(f"{t:+.3f}  | {p1:.4f}   | {np.round(x, 4)!s:19} | {np.round(xc, 4)!s:19} | {common.fidelity(x, t):.6f}")
