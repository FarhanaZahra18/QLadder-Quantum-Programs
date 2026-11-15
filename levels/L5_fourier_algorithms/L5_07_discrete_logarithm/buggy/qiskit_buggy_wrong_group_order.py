"""L5-07 BUGGY (qiskit): wrong_group_order.

The classical step works mod p = 5 instead of mod the order of g, r = 4 (the exponents
live mod r, not mod p). The quantum part is correct. For x = 0 and x = 1 the wrong
arithmetic still lands on the right answer, even MORE often than the correct code.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_07_common", Path(__file__).parent.parent / "common.py")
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
    r = common.P                                           # BUG: group order taken as p = 5 instead of r = 4
    if np.gcd(c, r) != 1:
        return None                                        # c not invertible mod r: try again
    x = (d * pow(c, -1, r)) % r
    return x if pow(common.G, x, common.P) == h else None


def p_success(x: int) -> float:
    h = common.h_of(x)
    return round(sum(p for (c, d), p in outcome_probs(x).items() if solve(c, d, h) == x), 6)
