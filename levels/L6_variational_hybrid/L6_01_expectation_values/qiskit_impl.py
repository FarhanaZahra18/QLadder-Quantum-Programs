"""L6-01 Expectation values (Qiskit).

<H> for H = 0.5 ZZ - 0.8 XI + 0.3 IY + 0.2 YX, two ways:
  exact    : StatevectorEstimator with a SparsePauliOp
  measured : per Pauli term, rotate into the Z basis, read the probabilities, average the parity
Qiskit Pauli labels are little-endian (rightmost character = qubit 0), so q0-first labels are reversed.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_01_common", Path(__file__).parent / "common.py")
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
            qc.sdg(q)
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


if __name__ == "__main__":
    print(ansatz(common.COMPLEX_PARAMS[1]).draw())
    print("H =", " + ".join(f"{c}*{p}" for c, p in common.TERMS), "  (labels q0 first)")
    print("Qiskit SparsePauliOp (little-endian labels):", observable().paulis.to_labels())
    print("params (a, b, c)        | exact <H> | measured <H> | 4000 shots | classical")
    for prm in common.PARAMS:
        print(f"{str(tuple(round(x, 3) for x in prm)):23} | {exact_expectation(prm):+.4f}   | "
              f"{measured_expectation(prm):+.4f}      | {measured_expectation(prm, common.SHOTS):+.4f}    | "
              f"{common.classical_expectation(prm):+.4f}")
    prm = common.COMPLEX_PARAMS[1]
    print("per term at", prm, ":", {label: round(measured_term(prm, label), 4) for _, label in common.TERMS})
