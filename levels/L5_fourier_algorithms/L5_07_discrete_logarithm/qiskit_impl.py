"""L5-07 Discrete logarithm, tiny case (Qiskit).

Given g = 2, p = 5 and h = g^x mod 5, find x (g has order r = 4).
QUANTUM PART (Shor's discrete-log circuit):
  register a: q0 q1, register b: q2 q3 (each MSB first), work: q4 q5 q6 = 1
  H on a and b ->  work = g^a * h^b mod 5   (controlled multiplications by g^(2^k) and h^(2^k))
  -> inverse QFT on a and on b -> measure (c, d).
  Since g^a h^b = g^(a + x b), the only outcomes are pairs with  d = x c (mod r).
CLASSICAL PART: if c is invertible mod r (c = 1 or 3):  x = d * c^-1 (mod r); check g^x = h.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A = [0, 1]
B = [2, 3]
WORK = [4, 5, 6]


def inverse_qft(qc, q):
    n = len(q)
    for i in range(n // 2):
        qc.swap(q[i], q[n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
        qc.h(q[j])


def build_circuit(x: int = 3) -> QuantumCircuit:
    h = common.h_of(x)
    qc = QuantumCircuit(7)
    qc.x(WORK[-1])                                         # work = 1
    qc.h(A + B)
    for reg, base in ((A, common.G), (B, h)):
        for j, ctrl in enumerate(reg):
            k = pow(base, 2 ** (len(reg) - 1 - j), common.P)
            qc.append(UnitaryGate(common.mult_matrix(k), label=f"x{k}").control(1), [ctrl] + WORK[::-1])
    inverse_qft(qc, A)
    inverse_qft(qc, B)
    return qc


def outcome_probs(x: int) -> dict[tuple[int, int], float]:
    """P(c, d) with c read from register a and d from register b (both MSB first)."""
    p = Statevector.from_instruction(build_circuit(x)).probabilities(list(range(4))[::-1])
    return {(k >> 2, k & 3): round(float(v), 6) for k, v in enumerate(p) if v > 1e-9}


def solve(c: int, d: int, h: int):
    """Classical step for one measured (c, d). Returns x or None."""
    r = common.R
    if np.gcd(c, r) != 1:
        return None                                        # c not invertible mod r: try again
    x = (d * pow(c, -1, r)) % r
    return x if pow(common.G, x, common.P) == h else None


def p_success(x: int) -> float:
    h = common.h_of(x)
    return round(sum(p for (c, d), p in outcome_probs(x).items() if solve(c, d, h) == x), 6)


if __name__ == "__main__":
    print(build_circuit(3).draw())
    print("x | h = 2^x mod 5 | outcomes (c, d): P                       | P(x found)")
    for x in range(4):
        print(f"{x} |       {common.h_of(x)}       | {str(outcome_probs(x)):40} | {p_success(x)}")
