"""L9-03 shared data: one-qubit process tomography, Pauli transfer matrix and Choi state.

Send the 4 inputs |0>, |1>, |+>, |+i> through the unknown channel E and rebuild each output by state
tomography (X, Y, Z measurements). By linearity:
    E(I) = E(|0><0|) + E(|1><1|)     E(Z) = E(|0><0|) - E(|1><1|)
    E(X) = 2 E(|+><+|) - E(I)        E(Y) = 2 E(|+i><+i|) - E(I)
Pauli transfer matrix R[i][j] = 1/2 Tr(P_i E(P_j))  (row 0 = (1, 0, 0, 0) for a trace-preserving channel).
Choi state  Lambda = (I (x) E)(|Phi+><Phi+|) = 1/4 sum_P P^T (x) E(P)   (reference qubit first)
E is a valid (CPTP) channel iff Lambda >= 0 and Tr_system Lambda = I/2.
Process fidelity with a unitary U: <Phi_U| Lambda |Phi_U>, |Phi_U> = (I (x) U)|Phi+>.
"""
import numpy as np

CHANNELS = {
    "hadamard": [("h",)],
    "rx_damped": [("rx", 0.5), ("amp", 0.3)],                      # RX(0.5), then amplitude damping 0.3
    "s_depolarised": [("s",), ("depol", 0.1)],
    "dephasing": [("phase_flip", 0.5)],                            # destroys X and Y completely
}
TARGETS = {"hadamard": "h", "rx_damped": "rx", "s_depolarised": "s"}
INPUTS = ("0", "1", "+", "+i")
BASES = ("X", "Y", "Z")
_I, _X = np.eye(2), np.array([[0, 1], [1, 0]], dtype=complex)
_Y, _Z = np.array([[0, -1j], [1j, 0]]), np.diag([1, -1]).astype(complex)
PAULIS = (_I, _X, _Y, _Z)
PHI = np.array([1, 0, 0, 1]) / np.sqrt(2)


def unitary(name, *args):
    if name == "h":
        return np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    if name == "s":
        return np.diag([1, 1j])
    if name == "rx":
        t = args[0]
        return np.cos(t / 2) * _I - 1j * np.sin(t / 2) * _X
    raise KeyError(name)


def kraus(op):
    if op[0] == "amp":
        g = op[1]
        return [np.array([[1, 0], [0, np.sqrt(1 - g)]]), np.array([[0, np.sqrt(g)], [0, 0]])]
    if op[0] == "depol":
        p = op[1]
        return [np.sqrt(1 - p) * _I] + [np.sqrt(p / 3) * P for P in (_X, _Y, _Z)]
    if op[0] == "phase_flip":
        p = op[1]
        return [np.sqrt(1 - p) * _I, np.sqrt(p) * _Z]
    return [unitary(*op)]


def apply_channel(name, rho):
    for op in CHANNELS[name]:
        rho = sum(k @ rho @ k.conj().T for k in kraus(op))
    return rho


def expected_choi(name) -> np.ndarray:
    """Direct from the Kraus operators: (I (x) E) applied to |Phi+><Phi+|."""
    lam = np.outer(PHI, PHI.conj()).astype(complex)
    for op in CHANNELS[name]:
        lam = sum(np.kron(_I, k) @ lam @ np.kron(_I, k).conj().T for k in kraus(op))
    return lam


def state_from_expectations(ex, ey, ez) -> np.ndarray:
    return (_I + ex * _X + ey * _Y + ez * _Z) / 2


def expectation(probs) -> float:
    return float(probs[0] - probs[1])


def images_of_paulis(outputs: dict):
    """outputs[input] = output density matrix. Returns (E(I), E(X), E(Y), E(Z))."""
    e_i = outputs["0"] + outputs["1"]
    return e_i, 2 * outputs["+"] - e_i, 2 * outputs["+i"] - e_i, outputs["0"] - outputs["1"]


def ptm(outputs: dict) -> np.ndarray:
    imgs = images_of_paulis(outputs)
    return np.array([[0.5 * np.trace(Pi @ Ej).real for Ej in imgs] for Pi in PAULIS])


def choi(outputs: dict) -> np.ndarray:
    return sum(np.kron(P.T, E) for P, E in zip(PAULIS, images_of_paulis(outputs))) / 4


def is_cptp(lam, tol=1e-9) -> bool:
    reduced = lam.reshape(2, 2, 2, 2).trace(axis1=1, axis2=3)     # trace out the system (second) qubit
    return bool(np.linalg.eigvalsh(lam).min() > -tol and np.allclose(reduced, _I / 2, atol=tol))


def process_fidelity(lam, u) -> float:
    phi_u = np.kron(_I, u) @ PHI
    return float(np.real(phi_u.conj() @ lam @ phi_u))
