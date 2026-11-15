"""L6-01 BUGGY (qiskit): y_basis_sign_flipped.

The Y-basis rotation uses S instead of S-dagger before H, so every measured Y factor comes out
with the wrong sign (the circuit measures -Y). The exact expectation path is still correct.
For real-amplitude states every term with an odd number of Y factors is 0, so the bug is invisible there.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def ansatz(params) -> QuantumCircuit:
    a, b, c = params
    qc = QuantumCircuit(2)
    qc.ry(a, 0)
    qc.rx(b, 1)
    qc.cx(0, 1)
    qc.ry(c, 0)
    return qc


def build_circuit(params=common.COMPLEX_PARAMS[1]) -> QuantumCircuit:
    return ansatz(params)


def observable(terms=common.TERMS) -> SparsePauliOp:
    return SparsePauliOp.from_list([(label[::-1], coeff) for coeff, label in terms])


def exact_expectation(params) -> float:
    res = StatevectorEstimator().run([(ansatz(params), observable())]).result()
    return float(res[0].data.evs)


def rotate_to_z(qc: QuantumCircuit, label: str):
    for q, ch in enumerate(label):
        if ch == "X":
            qc.h(q)
        elif ch == "Y":
            qc.s(q)                    # BUG: S instead of Sdg, so this measures -Y
            qc.h(q)


def term_probs(params, label: str) -> dict:
    qc = ansatz(params)
    rotate_to_z(qc, label)
    p = Statevector.from_instruction(qc).probabilities_dict()
    return {bits[::-1]: v for bits, v in p.items()}                    # q0-first keys


def measured_term(params, label: str, shots=None) -> float:
    p = term_probs(params, label)
    return common.parity_expectation(common.sample(p, shots) if shots else p, label)


def measured_expectation(params, shots=None) -> float:
    return sum(c * measured_term(params, label, shots) for c, label in common.TERMS)

