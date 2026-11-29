"""L9-09 shared data: a POVM (generalised measurement) on one qubit, built from one ancilla.

A POVM is a set of positive operators E_k with sum E_k = I; outcome k has probability Tr(E_k rho).
Unlike a projective measurement it can have more than 2 outcomes on a qubit.
Naimark dilation: write each (rank-1) element as E_k = |v_k><v_k|, stack the rows <v_k| into a 4 x 2 matrix V
(V^dagger V = sum E_k = I, an isometry), complete it to a 4 x 4 unitary U, apply U to |psi>|0> and measure
both qubits: outcome k = 2 * q0 + q1.
Examples:
  usd   unambiguous discrimination of |0> and |+>: "it was |+>", "it was |0>", "don't know".
        Never wrong; succeeds with probability 1 - |<0|+>| = 0.293.
  trine three elements 2/3 |t_k><t_k|, Bloch vectors 120 degrees apart in the X-Z plane.
  sic   four elements 1/2 |t_k><t_k|, Bloch vectors on a tetrahedron (symmetric, informationally complete).
"""
import numpy as np

INPUTS = {"0": [], "1": [("x",)], "+": [("h",)], "+i": [("h",), ("s",)], "generic": [("ry", 1.1), ("rz", 0.4)]}
_I = np.eye(2)
OVERLAP = 1 / np.sqrt(2)                                           # |<0|+>|


def bloch_ket(x, y, z) -> np.ndarray:
    """Pure state with Bloch vector (x, y, z), |r| = 1."""
    theta, phi = np.arccos(np.clip(z, -1, 1)), np.arctan2(y, x)
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


TRINE = [bloch_ket(np.sin(a), 0, np.cos(a)) for a in (0, 2 * np.pi / 3, 4 * np.pi / 3)]
TETRA = [bloch_ket(*(v / np.linalg.norm(v))) for v in
         (np.array([0, 0, 3.0]), np.array([2 * np.sqrt(2), 0, -1]),
          np.array([-np.sqrt(2), np.sqrt(6), -1]), np.array([-np.sqrt(2), -np.sqrt(6), -1]))]


def rank_one_rows(elements):
    """Rows <v_k| with E_k = |v_k><v_k| (each element must be rank <= 1), padded to 4 outcomes."""
    rows = []
    for e in elements:
        w, v = np.linalg.eigh((e + e.conj().T) / 2)
        if w[0] > 1e-9:
            raise ValueError("element is not rank 1")
        rows.append(np.sqrt(max(w[1], 0.0)) * v[:, 1].conj())
    while len(rows) < 4:
        rows.append(np.zeros(2))
    return np.array(rows)


def naimark_unitary(elements) -> np.ndarray:
    """4 x 4 unitary, q0-first basis |q0 q1>; its columns for |0>|0> and |1>|0> (indices 0 and 2) are V."""
    v = rank_one_rows(elements)                                    # 4 x 2
    rng = np.random.default_rng(0)
    m = np.column_stack([v, rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))])
    q, r = np.linalg.qr(m)
    q = q * (np.diag(r) / np.abs(np.diag(r)))                      # signs so that diag(r) > 0
    return q[:, [0, 2, 1, 3]]


def born(elements, rho) -> np.ndarray:
    return np.real([np.trace(e @ rho) for e in elements])
