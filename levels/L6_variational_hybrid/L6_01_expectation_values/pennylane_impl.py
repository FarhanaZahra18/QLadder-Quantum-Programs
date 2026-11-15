"""L6-01 Expectation values (PennyLane). Same two ways as qiskit_impl.py:
  exact    : return qml.expval(H) with H a qml.Hamiltonian (wire 0 = first label character)
  measured : rotate into the Z basis by hand and return qml.probs, then average the parity
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def ansatz(params):
    a, b, c = params
    qml.RY(a, wires=0)
    qml.RX(b, wires=1)
    qml.CNOT(wires=[0, 1])
    qml.RY(c, wires=0)


def pauli_op(label: str):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


def observable(terms=common.TERMS):
    return qml.Hamiltonian([c for c, _ in terms], [pauli_op(p) for _, p in terms])


@qml.qnode(dev)
def _exact(params):
    ansatz(params)
    return qml.expval(observable())


def exact_expectation(params) -> float:
    return float(_exact(params))


def rotate_to_z(label: str):
    for q, ch in enumerate(label):
        if ch == "X":
            qml.Hadamard(wires=q)
        elif ch == "Y":
            qml.adjoint(qml.S)(wires=q)
            qml.Hadamard(wires=q)


@qml.qnode(dev)
def _rotated(params, label):
    ansatz(params)
    rotate_to_z(label)
    return qml.probs(wires=[0, 1])


def term_probs(params, label: str) -> dict:
    p = np.asarray(_rotated(params, label))
    return {format(i, "02b"): float(v) for i, v in enumerate(p)}


def measured_term(params, label: str, shots=None) -> float:
    p = term_probs(params, label)
    return common.parity_expectation(common.sample(p, shots) if shots else p, label)


def measured_expectation(params, shots=None) -> float:
    return sum(c * measured_term(params, label, shots) for c, label in common.TERMS)


if __name__ == "__main__":
    print(qml.draw(_exact)(common.COMPLEX_PARAMS[1]))
    print("params (a, b, c)        | exact <H> | measured <H> | 4000 shots | classical")
    for prm in common.PARAMS:
        print(f"{str(tuple(round(x, 3) for x in prm)):23} | {exact_expectation(prm):+.4f}   | "
              f"{measured_expectation(prm):+.4f}      | {measured_expectation(prm, common.SHOTS):+.4f}    | "
              f"{common.classical_expectation(prm):+.4f}")
