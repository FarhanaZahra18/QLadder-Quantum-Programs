"""L6-01 Expectation values (Cirq). Same two ways as qiskit_impl.py:
  exact    : Simulator.simulate_expectation_values with a cirq.PauliSum
  measured : rotate into the Z basis by hand, take the final-state probabilities, average the parity
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def ansatz(params) -> cirq.Circuit:
    a, b, c = params
    return cirq.Circuit([cirq.ry(a).on(Q[0]), cirq.rx(b).on(Q[1]), cirq.CNOT(Q[0], Q[1]), cirq.ry(c).on(Q[0])])


def observable(terms=common.TERMS) -> cirq.PauliSum:
    total = cirq.PauliSum()
    for coeff, label in terms:
        total += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(label) if ch != "I"}, coefficient=coeff)
    return total


def exact_expectation(params) -> float:
    return float(np.real(SIM.simulate_expectation_values(ansatz(params), observables=[observable()])[0]))


def rotate_to_z(label: str):
    ops = []
    for q, ch in enumerate(label):
        if ch == "X":
            ops.append(cirq.H(Q[q]))
        elif ch == "Y":
            ops += [cirq.S(Q[q]) ** -1, cirq.H(Q[q])]
    return ops


def term_probs(params, label: str) -> dict:
    c = ansatz(params) + cirq.Circuit(rotate_to_z(label))
    s = SIM.simulate(c, qubit_order=Q).final_state_vector
    return {format(i, "02b"): float(abs(v) ** 2) for i, v in enumerate(s)}


def measured_term(params, label: str, shots=None) -> float:
    p = term_probs(params, label)
    return common.parity_expectation(common.sample(p, shots) if shots else p, label)


def measured_expectation(params, shots=None) -> float:
    return sum(c * measured_term(params, label, shots) for c, label in common.TERMS)


if __name__ == "__main__":
    print(ansatz(common.COMPLEX_PARAMS[1]))
    print("params (a, b, c)        | exact <H> | measured <H> | 4000 shots | classical")
    for prm in common.PARAMS:
        print(f"{str(tuple(round(x, 3) for x in prm)):23} | {exact_expectation(prm):+.4f}   | "
              f"{measured_expectation(prm):+.4f}      | {measured_expectation(prm, common.SHOTS):+.4f}    | "
              f"{common.classical_expectation(prm):+.4f}")
