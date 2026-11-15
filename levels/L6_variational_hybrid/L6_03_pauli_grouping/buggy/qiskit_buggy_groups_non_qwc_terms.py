"""L6-03 BUGGY (qiskit): groups_non_qwc_terms.

Terms are grouped when they commute as operators instead of qubit-wise. XXII and YYII commute
(two anticommuting positions), so YYII joins the XX group and is measured in the X basis: it reports <XXII>.
The number of circuits is still 3, so a "fewer circuits" check passes too.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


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


def ansatz(thetas, us) -> QuantumCircuit:
    qc = QuantumCircuit(N)
    for k, t in enumerate(thetas):
        qc.ry(t, k)
    for k in range(N - 1):
        qc.cx(k, k + 1)
    for k, u in enumerate(us):
        qc.rx(u, k)
    return qc


def build_circuit(thetas=common.ANSATZ_PARAMS[1][0], us=common.ANSATZ_PARAMS[1][1]) -> QuantumCircuit:
    return ansatz(thetas, us)


def basis_probs(thetas, us, basis: str) -> dict:
    qc = ansatz(thetas, us)
    for q, ch in enumerate(basis):
        if ch == "X":
            qc.h(q)
        elif ch == "Y":
            qc.sdg(q)
            qc.h(q)
    return {b[::-1]: v for b, v in Statevector.from_instruction(qc).probabilities_dict().items()}


def grouped_expectation(thetas, us, terms=common.TERMS):
    """(<H>, number of circuits used)."""
    groups = group_terms(terms)
    total = 0.0
    for g in groups:
        p = basis_probs(thetas, us, common.group_basis(g))
        total += sum(c * common.parity_expectation(p, label) for c, label in g)
    return total, len(groups)


def exact_expectation(thetas, us, terms=common.TERMS) -> float:
    op = SparsePauliOp.from_list([(label[::-1], c) for c, label in terms])
    return float(StatevectorEstimator().run([(ansatz(thetas, us), op)]).result()[0].data.evs)


def qiskit_group_count(terms=common.TERMS) -> int:
    op = SparsePauliOp.from_list([(label[::-1], c) for c, label in terms])
    return len(op.group_commuting(qubit_wise=True))

