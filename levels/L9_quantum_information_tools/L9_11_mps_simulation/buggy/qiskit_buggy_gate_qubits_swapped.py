"""L9-11 BUGGY (qiskit): gate_qubits_swapped.

The two-qubit gate is contracted with the roles of qubits k and k+1 exchanged, so a CNOT acts with control and
target swapped. CZ is symmetric and is not affected; bond dimensions and normalisation always look fine.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

_spec = importlib.util.spec_from_file_location("l9_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _center(tensors, k):
    """Make tensors left of k left-orthonormal and right of k+1 right-orthonormal (QR sweeps), so the SVD of
    the merged pair gives the true Schmidt values across the cut k | k+1."""
    for i in range(k):
        l, _, r = tensors[i].shape
        q, rr = np.linalg.qr(tensors[i].reshape(l * 2, r))
        tensors[i] = q.reshape(l, 2, q.shape[1])
        tensors[i + 1] = np.einsum("ab,bjr->ajr", rr, tensors[i + 1])
    for i in range(len(tensors) - 1, k + 1, -1):
        l, _, r = tensors[i].shape
        q, rr = np.linalg.qr(tensors[i].reshape(l, 2 * r).T)
        tensors[i] = q.T.reshape(q.shape[1], 2, r)
        tensors[i - 1] = np.einsum("ljr,rb->ljb", tensors[i - 1], rr.T)


def mps_run(ops, chi=None, n=common.N):
    """Returns (tensors, Schmidt values per bond, total discarded weight). Tensors have shape (left, 2, right)."""
    tensors = [np.array([1, 0], dtype=complex).reshape(1, 2, 1) for _ in range(n)]
    schmidt = [np.array([1.0]) for _ in range(n - 1)]
    discarded = 0.0
    for op in ops:
        if op[0] in ("cx", "cz"):
            k = op[1]
            assert op[2] == k + 1, "nearest neighbours only"
            _center(tensors, k)
            u = common.gate(op[0]).reshape(2, 2, 2, 2)
            theta = np.einsum("lar,rbs->labs", tensors[k], tensors[k + 1])
            theta = np.einsum("badc,lcds->labs", u, theta)         # BUG: qubits k and k+1 swapped
            l, _, _, s = theta.shape
            uu, sv, vh = np.linalg.svd(theta.reshape(l * 2, 2 * s), full_matrices=False)
            keep = int(np.sum(sv > 1e-12))
            if chi is not None:
                keep = min(keep, chi)
            discarded += float(np.sum(sv[keep:] ** 2) / np.sum(sv ** 2))
            sv = sv[:keep] / np.linalg.norm(sv[:keep])             # renormalise after truncation
            schmidt[k] = sv
            tensors[k] = uu[:, :keep].reshape(l, 2, keep)
            tensors[k + 1] = (sv[:, None] * vh[:keep]).reshape(keep, 2, s)
        else:
            q = op[-1]
            tensors[q] = np.einsum("ij,ljr->lir", common.gate(op[0], *op[1:-1]), tensors[q])
    return tensors, schmidt, discarded


def mps_state(tensors) -> np.ndarray:
    psi = tensors[0]
    for t in tensors[1:]:
        psi = np.einsum("...r,rbs->...bs", psi, t)
    return psi.reshape(-1)                                         # q0-first


def bond_dims(tensors) -> list:
    return [t.shape[2] for t in tensors[:-1]]


def build_circuit(ops=None) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in common.CIRCUITS["brick_cx"] if ops is None else ops:
        if op[0] in ("ry", "rz"):
            getattr(qc, op[0])(op[1], op[2])
        else:
            getattr(qc, op[0])(*op[1:])
    return qc


def statevector(ops) -> np.ndarray:
    return Statevector(build_circuit(ops).reverse_bits()).data    # q0-first


def aer_mps(ops):
    """(state vector q0-first, Schmidt values at each cut) from AerSimulator(method='matrix_product_state')."""
    qc = build_circuit(ops)
    qc.save_statevector()
    qc.save_matrix_product_state()
    data = AerSimulator(method="matrix_product_state").run(qc).result().data()
    psi = np.asarray(data["statevector"]).reshape([2] * common.N).transpose(range(common.N - 1, -1, -1)).reshape(-1)
    return psi, [np.asarray(lam) for lam in data["matrix_product_state"][1]]
