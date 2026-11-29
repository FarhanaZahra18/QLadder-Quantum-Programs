"""L9-10 Clifford / stabilizer simulation (Qiskit).

A hand-written tableau simulator (update rules below) on 10-qubit Clifford circuits, checked against
qiskit.quantum_info.StabilizerState and against a full Statevector; then a 200-qubit circuit that only
the tableau can handle.
"""
import importlib.util
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import StabilizerState, Statevector

_spec = importlib.util.spec_from_file_location("l9_10_common", Path(__file__).parent / "common.py")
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


if __name__ == "__main__":
    for name, ops in common.CIRCUITS.items():
        s = stabilizers(ops)
        same = common.canonical(s) == common.canonical(library_stabilizers(ops))
        psi = statevector(ops)
        plus_one = all(np.isclose(np.vdot(psi, common.pauli_matrix(l) @ psi).real, 1) for l in s)
        outcomes = "".join("r" if (o := common.z_outcome(s, k)) is None else str(o) for k in range(common.N))
        print(f"{name:<9} {len(ops):>3} gates  same group as StabilizerState: {same}  all <S> = +1: {plus_one}  "
              f"Z outcomes q0..q9: {outcomes}")
    print("first stabilizers of 'random':", stabilizers(common.CIRCUITS["random"])[:3])
    big = common.random_ops(n=200, gates=4000, seed=1)
    t = time.perf_counter()
    s = stabilizers(big, 200)
    print(f"200 qubits, 4000 gates: tableau in {time.perf_counter() - t:.2f} s "
          f"(a state vector would need 2^200 amplitudes); {sum(l[0] == '-' for l in s)} stabilizers have sign -")
