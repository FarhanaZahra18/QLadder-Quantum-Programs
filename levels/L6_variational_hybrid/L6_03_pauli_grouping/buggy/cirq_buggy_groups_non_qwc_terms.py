"""L6-03 BUGGY (cirq): groups_non_qwc_terms.

Terms are grouped when they commute as operators instead of qubit-wise. XXII and YYII commute
(two anticommuting positions), so YYII joins the XX group and is measured in the X basis: it reports <XXII>.
The number of circuits is still 3, so a "fewer circuits" check passes too.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def group_terms(terms=common.TERMS):
    groups = []
    for coeff, label in terms:
        for g in groups:
            if all(common.commute(label, other) for _, other in g):     # BUG: full commutation, not qubit-wise
                g.append((coeff, label))
                break
        else:
            groups.append([(coeff, label)])
    return groups


def ansatz(thetas, us) -> cirq.Circuit:
    ops = [cirq.ry(t).on(Q[k]) for k, t in enumerate(thetas)]
    ops += [cirq.CNOT(Q[k], Q[k + 1]) for k in range(N - 1)]
    ops += [cirq.rx(u).on(Q[k]) for k, u in enumerate(us)]
    return cirq.Circuit(ops)


def basis_probs(thetas, us, basis: str) -> dict:
    ops = []
    for q, ch in enumerate(basis):
        if ch == "X":
            ops.append(cirq.H(Q[q]))
        elif ch == "Y":
            ops += [cirq.S(Q[q]) ** -1, cirq.H(Q[q])]
    s = SIM.simulate(ansatz(thetas, us) + cirq.Circuit(ops), qubit_order=Q).final_state_vector
    return {format(i, f"0{N}b"): float(abs(v) ** 2) for i, v in enumerate(s)}


def grouped_expectation(thetas, us, terms=common.TERMS):
    groups = group_terms(terms)
    total = 0.0
    for g in groups:
        p = basis_probs(thetas, us, common.group_basis(g))
        total += sum(c * common.parity_expectation(p, label) for c, label in g)
    return total, len(groups)


def exact_expectation(thetas, us, terms=common.TERMS) -> float:
    H = cirq.PauliSum()
    for c, label in terms:
        H += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(label) if ch != "I"}, coefficient=c)
    return float(np.real(SIM.simulate_expectation_values(ansatz(thetas, us), observables=[H])[0]))

