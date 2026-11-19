"""L6-15 shared model and exact reference for Trotterised time evolution.

Transverse-field Ising chain, 3 qubits, open ends (q0 first):
    H = -J (Z0 Z1 + Z1 Z2) - h (X0 + X1 + X2),   J = 1, h = 0.7
Start in |000>, evolve for time T = 1.5.
First-order (Lie-Trotter) product with n steps of dt = T / n:
    exp(-iHT) ~ [ exp(-i H_ZZ dt) exp(-i H_X dt) ]^n
    exp(-i (-J) dt Z Z) = RZZ(-2 J dt),   exp(-i (-h) dt X) = RX(-2 h dt)
The state error falls like 1/n (so the infidelity 1 - F falls like 1/n^2), because H_ZZ and H_X do not commute.
"""
import numpy as np

N, J, H_FIELD, T = 3, 1.0, 0.7, 1.5
STEPS = [1, 2, 4, 8, 16, 32]

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Z": np.diag([1.0, -1.0])}


def _op(label: str) -> np.ndarray:
    m = np.array([[1.0]])
    for ch in label:
        m = np.kron(m, _P[ch])
    return m


def hamiltonian(j=J, h=H_FIELD) -> np.ndarray:
    zz = _op("ZZI") + _op("IZZ")
    x = _op("XII") + _op("IXI") + _op("IIX")
    return -j * zz - h * x


def exact_state(t=T, j=J, h=H_FIELD) -> np.ndarray:
    w, v = np.linalg.eigh(hamiltonian(j, h))
    psi0 = np.zeros(2 ** N)
    psi0[0] = 1
    return v @ (np.exp(-1j * w * t) * (v.conj().T @ psi0))


def z0(state) -> float:
    return float(np.real(np.vdot(state, _op("ZII") @ state)))


def fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2)
