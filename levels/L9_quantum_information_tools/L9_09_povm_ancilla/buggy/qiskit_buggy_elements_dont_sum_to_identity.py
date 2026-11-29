"""L9-09 BUGGY (qiskit): elements_dont_sum_to_identity.

The SIC elements get weight 1/4 instead of 1/2, so they sum to I/2 and Tr(E_k rho) sums to 0.5. The Naimark
construction normalises V when it completes it to a unitary, so the circuit still gives the right outcome
probabilities: only checks on the elements themselves see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def povm(name: str) -> list:
    if name == "usd":
        c = 1 / (1 + common.OVERLAP)
        one, minus = np.diag([0, 1]), np.full((2, 2), 0.5) * np.array([[1, -1], [-1, 1]])
        e1, e2 = c * one, c * minus                                # "it was |+>", "it was |0>"
        return [e1, e2, np.eye(2) - e1 - e2]
    if name == "trine":
        return [2 / 3 * np.outer(t, t.conj()) for t in common.TRINE]
    if name == "sic":
        return [0.25 * np.outer(t, t.conj()) for t in common.TETRA]  # BUG: weight 1/4, elements sum to I/2
    raise KeyError(name)


def prepare(inp) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.INPUTS[inp]:
        getattr(qc, op[0])(*op[1:], 0)
    return qc


def build_circuit(name="sic", inp="generic") -> QuantumCircuit:
    qc = prepare(inp)
    qc.unitary(common.naimark_unitary(povm(name)), [1, 0], label=f"U_{name}")   # q1 is the low bit of the matrix
    qc.measure_all()
    return qc


def outcome_probs(name, inp) -> np.ndarray:
    qc = prepare(inp)
    qc.unitary(common.naimark_unitary(povm(name)), [1, 0])
    return Statevector(qc.reverse_bits()).probabilities()         # index 2 * q0 + q1


def input_state(inp) -> np.ndarray:
    qc = QuantumCircuit(1)
    for op in common.INPUTS[inp]:
        getattr(qc, op[0])(*op[1:], 0)
    return DensityMatrix(qc).data
