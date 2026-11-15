"""L3-06 shared matrices. ALL matrices here are written qubit-0-first
(basis order |q0 q1> = |00>, |01>, |10>, |11>), the textbook convention."""
import numpy as np

SQRT_X = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])          # V, with V @ V = X
CV = np.block([[np.eye(2), np.zeros((2, 2))], [np.zeros((2, 2)), SQRT_X]])  # controlled-V, control q0
ISWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]])
NOT_UNITARY = np.array([[1, 1], [0, 1]])


def random_unitary(n_qubits: int, seed: int = 7):
    rng = np.random.default_rng(seed)
    d = 2 ** n_qubits
    Z = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    Q, R = np.linalg.qr(Z)
    return Q * (np.diag(R) / abs(np.diag(R)))


def require_unitary(U):
    U = np.asarray(U, dtype=complex)
    if U.shape[0] != U.shape[1] or not np.allclose(U.conj().T @ U, np.eye(U.shape[0]), atol=1e-10):
        raise ValueError("matrix is not unitary")
    return U


def swap_qubit_order(U):
    """The same 2-qubit gate with the roles of q0 and q1 exchanged."""
    S = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    return S @ U @ S
