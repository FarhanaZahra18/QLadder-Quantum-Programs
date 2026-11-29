"""L9-11 Matrix product state simulation (PennyLane).

Same hand-written MPS simulator as qiskit_impl.py, compared with default.qubit state vectors. PennyLane's
default.tensor (MPS) device needs the quimb package, which is not in requirements.txt.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)
GATES = {"h": qml.Hadamard, "x": qml.PauliX, "cx": qml.CNOT, "cz": qml.CZ, "ry": qml.RY, "rz": qml.RZ}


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
            theta = np.einsum("abcd,lcds->labs", u, theta)         # u[out_k, out_k+1, in_k, in_k+1]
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


@qml.qnode(dev)
def _state(ops):
    for op in ops:
        if op[0] in ("ry", "rz"):
            GATES[op[0]](op[1], wires=op[2])
        elif op[0] in ("cx", "cz"):
            GATES[op[0]](wires=[op[1], op[2]])
        else:
            GATES[op[0]](wires=op[1])
    return qml.state()


def statevector(ops) -> np.ndarray:
    return np.asarray(_state(ops))                                 # wire 0 is the leftmost bit


if __name__ == "__main__":
    for name, ops in common.CIRCUITS.items():
        t, _, _ = mps_run(ops)
        print(f"{name:<9} bond dims {bond_dims(t)}   F with state vector {common.fidelity(mps_state(t), statevector(ops)):.10f}")
