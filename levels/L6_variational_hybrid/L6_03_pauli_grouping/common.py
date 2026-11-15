"""L6-03 shared Hamiltonian, test states and classical reference for Pauli grouping.

H has 10 Pauli terms on 4 qubits (label character k acts on qubit k). Measuring each term separately needs
10 circuits. Terms that are QUBIT-WISE COMMUTING (on every qubit the letters are equal or one is I) can share
one measurement basis, so one circuit measures the whole group.
Note: XX and YY commute as operators but not qubit-wise, so they cannot share a single-qubit basis.
Ansatz: RY(t_k) on every qubit, CNOT chain 0->1->2->3, RX(u_k) on every qubit.
"""
import numpy as np

N = 4
TERMS = [(0.5, "ZZII"), (0.5, "IZZI"), (0.5, "IIZZ"), (0.3, "XXII"), (0.3, "YYII"),
         (-0.4, "IXXI"), (0.2, "ZIIZ"), (-0.25, "XIIX"), (0.35, "IIXX"), (0.6, "XIII")]
SIMPLE_TERMS = [(0.5, "ZZII"), (-0.3, "IZIZ"), (0.6, "XIII"), (0.4, "IIXX")]      # no XX/YY pairs
ANSATZ_PARAMS = [
    ([0.3, 1.1, -0.7, 2.0], [0.0, 0.0, 0.0, 0.0]),
    ([0.3, 1.1, -0.7, 2.0], [0.5, -0.4, 0.9, 0.2]),
    ([np.pi / 2, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]),                           # GHZ state
    ([0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]),                                 # |0000>
]
STATE_NAMES = ["real ansatz", "complex ansatz", "GHZ", "|0000>"]

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def qubitwise_commute(p: str, q: str) -> bool:
    return all(a == b or a == "I" or b == "I" for a, b in zip(p, q))


def commute(p: str, q: str) -> bool:
    """Full operator commutation: an even number of positions where the letters anticommute."""
    return sum(a != b and a != "I" and b != "I" for a, b in zip(p, q)) % 2 == 0


def group_basis(group) -> str:
    """One measurement letter per qubit: the first non-I letter used on that qubit (Z if none)."""
    out = []
    for k in range(N):
        letters = [label[k] for _, label in group if label[k] != "I"]
        out.append(letters[0] if letters else "Z")
    return "".join(out)


def pauli_matrix(label: str) -> np.ndarray:
    m = np.array([[1.0]])
    for ch in label:
        m = np.kron(m, _P[ch])
    return m


def hamiltonian(terms=TERMS) -> np.ndarray:
    return sum(c * pauli_matrix(p) for c, p in terms)


def state(thetas, us) -> np.ndarray:
    def ry(t):
        return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])

    def rx(t):
        return np.array([[np.cos(t / 2), -1j * np.sin(t / 2)], [-1j * np.sin(t / 2), np.cos(t / 2)]])

    def layer(gates):
        m = np.array([[1.0]])
        for g in gates:
            m = np.kron(m, g)
        return m

    psi = np.zeros(2 ** N, dtype=complex)
    psi[0] = 1
    psi = layer([ry(t) for t in thetas]) @ psi
    for k in range(N - 1):
        cnot = np.zeros((2 ** N, 2 ** N))
        for i in range(2 ** N):
            bits = list(format(i, f"0{N}b"))
            if bits[k] == "1":
                bits[k + 1] = "1" if bits[k + 1] == "0" else "0"
            cnot[int("".join(bits), 2), i] = 1
        psi = cnot @ psi
    return layer([rx(u) for u in us]) @ psi


def classical_expectation(thetas, us, terms=TERMS) -> float:
    psi = state(thetas, us)
    return float(np.real(np.vdot(psi, hamiltonian(terms) @ psi)))


def parity_expectation(probs: dict, label: str) -> float:
    return float(sum(p * (-1) ** sum(int(b[k]) for k, ch in enumerate(label) if ch != "I") for b, p in probs.items()))
