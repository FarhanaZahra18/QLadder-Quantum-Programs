"""L9-10 Clifford / stabilizer simulation (PennyLane).

Same hand-written tableau as qiskit_impl.py. PennyLane's default.clifford device needs the stim package,
which is not in requirements.txt, so the check here is a default.qubit state vector: every stabilizer must have
qml.expval = +1, and the Z outcomes must match qml.probs.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)
GATES = {"h": qml.Hadamard, "s": qml.S}


def tableau(ops, n=common.N):
    """Stabilizer rows (x, z, r) of the state C|0...0>; row i starts as Z_i."""
    x, z, r = np.zeros((n, n), bool), np.eye(n, dtype=bool), np.zeros(n, bool)
    for op in ops:
        if op[0] == "h":
            q = op[1]
            r ^= x[:, q] & z[:, q]
            x[:, q], z[:, q] = z[:, q].copy(), x[:, q].copy()
        elif op[0] == "s":
            q = op[1]
            r ^= x[:, q] & z[:, q]
            z[:, q] ^= x[:, q]
        else:
            a, b = op[1], op[2]
            r ^= x[:, a] & z[:, b] & ~(x[:, b] ^ z[:, a])
            x[:, b] ^= x[:, a]
            z[:, a] ^= z[:, b]
    return x, z, r


def stabilizers(ops, n=common.N) -> list:
    x, z, r = tableau(ops, n)
    return [common.to_label(x[i], z[i], r[i]) for i in range(n)]


def _apply(ops):
    for op in ops:
        if op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            GATES[op[0]](wires=op[1])


@qml.qnode(dev)
def _expval(ops, word):
    _apply(ops)
    return qml.expval(qml.pauli.string_to_pauli_word(word))


@qml.qnode(dev)
def _probs(ops):
    _apply(ops)
    return [qml.probs(wires=k) for k in range(common.N)]


def stabilizer_expectations(ops) -> list:
    out = []
    for label in stabilizers(ops):
        word = label[1:]
        if set(word) == {"I"}:
            out.append(1.0 if label[0] == "+" else -1.0)
            continue
        out.append((1 if label[0] == "+" else -1) * float(_expval(ops, word)))
    return out


def z_probabilities(ops) -> list:
    return [float(p[1]) for p in _probs(ops)]                      # P(qubit k = 1)


if __name__ == "__main__":
    for name, ops in common.CIRCUITS.items():
        ev = stabilizer_expectations(ops)
        print(f"{name:<9} all stabilizer <S> = +1: {np.allclose(ev, 1)}   P(q_k = 1): {np.round(z_probabilities(ops), 2)}")
