"""L6-03 BUGGY (pennylane): groups_non_qwc_terms.

Terms are grouped when they commute as operators instead of qubit-wise. XXII and YYII commute
(two anticommuting positions), so YYII joins the XX group and is measured in the X basis: it reports <XXII>.
The number of circuits is still 3, so a "fewer circuits" check passes too.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
dev = qml.device("default.qubit", wires=N)
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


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


def ansatz(thetas, us):
    for k, t in enumerate(thetas):
        qml.RY(t, wires=k)
    for k in range(N - 1):
        qml.CNOT(wires=[k, k + 1])
    for k, u in enumerate(us):
        qml.RX(u, wires=k)


@qml.qnode(dev)
def _probs(thetas, us, basis):
    ansatz(thetas, us)
    for q, ch in enumerate(basis):
        if ch == "X":
            qml.Hadamard(wires=q)
        elif ch == "Y":
            qml.adjoint(qml.S)(wires=q)
            qml.Hadamard(wires=q)
    return qml.probs(wires=range(N))


def basis_probs(thetas, us, basis: str) -> dict:
    return {format(i, f"0{N}b"): float(v) for i, v in enumerate(np.asarray(_probs(thetas, us, basis)))}


def grouped_expectation(thetas, us, terms=common.TERMS):
    groups = group_terms(terms)
    total = 0.0
    for g in groups:
        p = basis_probs(thetas, us, common.group_basis(g))
        total += sum(c * common.parity_expectation(p, label) for c, label in g)
    return total, len(groups)


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


@qml.qnode(dev)
def _exact(thetas, us, terms):
    ansatz(thetas, us)
    return qml.expval(qml.Hamiltonian([c for c, _ in terms], [_op(p) for _, p in terms]))


def exact_expectation(thetas, us, terms=common.TERMS) -> float:
    return float(_exact(thetas, us, terms))


def pennylane_group_count(terms=common.TERMS) -> int:
    return len(qml.pauli.group_observables([_op(p) for _, p in terms], grouping_type="qwc"))

