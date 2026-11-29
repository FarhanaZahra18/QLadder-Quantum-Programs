"""L9-10 BUGGY (qiskit): s_sign_missing.

The S update forgets its sign rule (r ^= x z), so S maps Y to +X instead of -X. The Pauli letters of every
stabilizer are still right; only signs go wrong, and only when S acts on a qubit carrying Y.
"""
import importlib.util
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import StabilizerState, Statevector

_spec = importlib.util.spec_from_file_location("l9_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def tableau(ops, n=common.N):
    """Stabilizer rows (x, z, r) of the state C|0...0>; row i starts as Z_i."""
    x, z, r = np.zeros((n, n), bool), np.eye(n, dtype=bool), np.zeros(n, bool)
    for op in ops:
        if op[0] == "h":
            q = op[1]
            r ^= x[:, q] & z[:, q]
            x[:, q], z[:, q] = z[:, q].copy(), x[:, q].copy()
        elif op[0] == "s":
            q = op[1]                                              # BUG: sign update r ^= x z missing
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


def build_circuit(ops=None, n=common.N) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    for op in common.CIRCUITS["random"] if ops is None else ops:
        getattr(qc, op[0])(*op[1:])
    return qc


def library_stabilizers(ops) -> list:
    labels = StabilizerState(build_circuit(ops)).clifford.to_labels(mode="S")
    return [l[0] + l[1:][::-1] for l in labels]                    # Qiskit writes q(n-1) ... q0


def statevector(ops) -> np.ndarray:
    return Statevector(build_circuit(ops).reverse_bits()).data    # q0-first
