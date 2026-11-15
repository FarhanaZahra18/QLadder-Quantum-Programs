"""L5-12 Quantum amplitude estimation (Qiskit).

Estimate a = P(|1>) after A = RY(theta) without sampling A many times:
  1. q3 -> A|0>,  H on the counting qubits q0 q1 q2
  2. counting qubit j controls Q^(2^(2-j)), Q = A S0 A^dag S_chi (the Grover operator of L4-07)
  3. inverse QFT, read m,  a_hat = sin^2(pi m / 8)
Controlled-Q only needs the two reflections controlled: if the control is off, A A^dag = I.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import ZGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
T = N
GOOD = "1"                       # the "good" state the oracle marks


def inverse_qft(qc, n=N):
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), k, j)
        qc.h(j)


def controlled_q(qc, c: int, theta: float):
    """controlled-(A S0 A^dag S_chi); rightmost acts first."""
    qc.append(ZGate().control(1, ctrl_state=GOOD, annotated=True), [T, c])   # S_chi: -1 on |good>
    qc.ry(-theta, T)                                                          # A^dag
    qc.cz(c, T)                                                               # S0 = 2|0><0| - I = Z
    qc.ry(theta, T)                                                           # A


def build_circuit(a: float = 0.3) -> QuantumCircuit:
    theta = common.theta_for(a)
    qc = QuantumCircuit(N + 1)
    qc.ry(theta, T)
    qc.h(range(N))
    qc.barrier()
    for j in range(N):
        for _ in range(2 ** (N - 1 - j)):
            controlled_q(qc, j, theta)
    qc.barrier()
    inverse_qft(qc)
    return qc


def m_probs(a: float) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(a)).probabilities(list(range(N))[::-1])


def estimate_distribution(a: float) -> dict:
    return common.estimate_distribution(m_probs(a))


def best_estimate(a: float) -> float:
    d = estimate_distribution(a)
    return max(d, key=d.get)


def p_within_bound(a: float) -> float:
    return sum(p for e, p in estimate_distribution(a).items() if abs(e - a) <= common.error_bound(a) + 1e-12)


if __name__ == "__main__":
    print(build_circuit(0.3).draw(fold=-1))
    print("true a  | best a_hat | P(best) | P(|a_hat - a| <= bound) | estimates")
    for a in common.TEST_A:
        d = estimate_distribution(a)
        print(f"{a:.4f}  | {best_estimate(a):.4f}     | {d[best_estimate(a)]:.3f}   | {p_within_bound(a):.3f}"
              f"                   | { {k: round(v, 3) for k, v in sorted(d.items())} }")
    print("8 / pi^2 =", round(8 / np.pi ** 2, 3))
