"""L9-07 shared data: detecting entanglement with the PPT test, negativity and a witness.

PPT (Peres-Horodecki): transpose qubit B only. If rho^(T_B) has a negative eigenvalue, rho is entangled;
for two qubits the converse also holds (no negative eigenvalue => separable).
Negativity N = sum of |negative eigenvalues of rho^(T_B)| = (||rho^(T_B)||_1 - 1) / 2; for a pure state
it equals lambda_1 lambda_2 (Schmidt coefficients); 0.5 for a Bell state.
Witness for |Phi+>: W = I/2 - |Phi+><Phi+|, so <W> = (1 - <XX> + <YY> - <ZZ>) / 4 from three correlators.
<W> < 0 proves entanglement, but <W> >= 0 proves nothing: W misses states far from |Phi+> (e.g. |Psi->).

Noisy Bell states: H, CNOT, then depolarising p on q0 = Werner state with w = 1 - 4p/3: entangled for p < 1/2.
"""
import numpy as np

STATES = {
    "bell": [("h", 0), ("cx", 0, 1)],
    "psi_minus": [("h", 0), ("cx", 0, 1), ("x", 1), ("z", 0)],     # (|01> - |10>) / sqrt 2
    "partial": [("ry", 1.0, 0), ("cx", 0, 1)],                     # cos 0.5 |00> + sin 0.5 |11>
    "product": [("ry", 0.8, 0), ("ry", 1.3, 1)],
}
NOISE_LEVELS = (0.0, 0.2, 0.45, 0.5, 0.6, 0.75)
for _p in NOISE_LEVELS:
    STATES[f"werner_{_p}"] = [("h", 0), ("cx", 0, 1), ("depol", _p, 0)]


def werner_negativity(p: float) -> float:
    w = 1 - 4 * p / 3
    return max(0.0, (3 * w - 1) / 4)


def werner_witness(p: float) -> float:
    return (1 - 3 * (1 - 4 * p / 3)) / 4


def witness_from_correlators(xx, yy, zz) -> float:
    return (1 - xx + yy - zz) / 4


def negativity_from_eigenvalues(w) -> float:
    return float(np.abs(w[w < -1e-12]).sum())
