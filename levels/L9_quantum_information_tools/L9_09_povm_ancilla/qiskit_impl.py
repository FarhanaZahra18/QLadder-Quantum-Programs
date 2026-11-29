"""L9-09 POVM using an ancilla (Qiskit).

The POVM elements are built here; common.naimark_unitary turns them into a two-qubit unitary, applied with
QuantumCircuit.unitary to the input on q0 and an ancilla q1 in |0>. Outcome k = 2 * q0 + q1.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent / "common.py")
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
        return [0.5 * np.outer(t, t.conj()) for t in common.TETRA]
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


if __name__ == "__main__":
    print(build_circuit().draw())
    for name in ("usd", "trine", "sic"):
        es = povm(name)
        print(f"{name}: {len(es)} elements, sum = I: {np.allclose(sum(es), np.eye(2))}")
        for inp in common.INPUTS:
            print(f"    |{inp:<7}> circuit {np.round(outcome_probs(name, inp), 4)}   "
                  f"Tr(E rho) {np.round(common.born(es, input_state(inp)), 4)}")
    p0, pp = outcome_probs("usd", "0"), outcome_probs("usd", "+")
    print(f"USD: input |0> says '+' with p = {p0[0]:.4f}; input |+> says '0' with p = {pp[1]:.4f}; "
          f"success {p0[1]:.4f} = 1 - 1/sqrt 2 = {1 - common.OVERLAP:.4f}")
