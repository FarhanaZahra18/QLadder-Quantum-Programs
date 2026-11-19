"""L6-16 shared model, Pauli algebra and classical references for fermion-to-qubit mappings.

4 fermionic modes (mode j <-> qubit j, q0 first). Hamiltonian (a small Hubbard-like ring):
    H = -t sum_{(i,j) in RING} (a_i^dag a_j + a_j^dag a_i) + U (n0 n1 + n2 n3) + sum_j eps_j n_j
RING = (0,1), (1,2), (2,3), (3,0): the last bond joins modes that are NOT neighbours in the qubit order.
CHAIN = the same without (3,0).
Reference: fermion operators built directly on the occupation basis |n0 n1 n2 n3>, with the sign
(-1)^(number of occupied modes before j). No Pauli algebra involved.
Mappings:
  Jordan-Wigner   a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2
  Bravyi-Kitaev   a_j^dag = (X_U X_j Z_P - i X_U Y_j Z_rho) / 2   (update / parity / rho sets, Seeley et al. 2012)
"""
import itertools

import numpy as np

N = 4
T_HOP, U_INT = 1.0, 2.0
EPS = [0.3, -0.2, 0.1, -0.4]
RING = [(0, 1), (1, 2), (2, 3), (3, 0)]
CHAIN = RING[:3]
OCCUPATIONS = ["1100", "1010", "0110", "1001", "1110"]

# ---------- Pauli algebra on q0-first labels ----------
_MUL = {("I", p): (1, p) for p in "IXYZ"}
_MUL.update({(p, "I"): (1, p) for p in "IXYZ"})
_MUL.update({(p, p): (1, "I") for p in "XYZ"})
_MUL.update({("X", "Y"): (1j, "Z"), ("Y", "X"): (-1j, "Z"), ("Y", "Z"): (1j, "X"),
             ("Z", "Y"): (-1j, "X"), ("Z", "X"): (1j, "Y"), ("X", "Z"): (-1j, "Y")})


def pauli_mul(a: dict, b: dict) -> dict:
    """Product of two Pauli sums {label: coeff}."""
    out = {}
    for la, ca in a.items():
        for lb, cb in b.items():
            phase, chars = 1, []
            for x, y in zip(la, lb):
                ph, ch = _MUL[(x, y)]
                phase *= ph
                chars.append(ch)
            key = "".join(chars)
            out[key] = out.get(key, 0) + phase * ca * cb
    return {k: v for k, v in out.items() if abs(v) > 1e-12}


def pauli_add(*sums) -> dict:
    out = {}
    for s in sums:
        for k, v in s.items():
            out[k] = out.get(k, 0) + v
    return {k: v for k, v in out.items() if abs(v) > 1e-12}


def scale(s: dict, c) -> dict:
    return {k: c * v for k, v in s.items()}


def dagger(s: dict) -> dict:
    return {k: np.conj(v) for k, v in s.items()}


def string(ops: dict) -> str:
    """{qubit: 'X'} -> 'XIII' style label."""
    return "".join(ops.get(q, "I") for q in range(N))


# ---------- Bravyi-Kitaev (n = 4) ----------
BK_UPDATE = {0: [1, 3], 1: [3], 2: [3], 3: []}
BK_PARITY = {0: [], 1: [0], 2: [1], 3: [1, 2]}
BK_FLIP = {0: [], 1: [0], 2: [], 3: [1, 2]}
BK_MATRIX = np.array([[1, 0, 0, 0], [1, 1, 0, 0], [0, 0, 1, 0], [1, 1, 1, 1]])   # b = BK_MATRIX n  (mod 2)


def bk_creation(j: int) -> dict:
    rho = BK_PARITY[j] if j % 2 == 0 else [q for q in BK_PARITY[j] if q not in BK_FLIP[j]]
    first = string({**{q: "X" for q in BK_UPDATE[j]}, **{q: "Z" for q in BK_PARITY[j]}, j: "X"})
    second = string({**{q: "X" for q in BK_UPDATE[j]}, **{q: "Z" for q in rho}, j: "Y"})
    return {first: 0.5, second: -0.5j}


def bk_bits(occupation: str) -> str:
    n = np.array([int(c) for c in occupation])
    return "".join(str(v) for v in BK_MATRIX @ n % 2)


# ---------- fermionic Hamiltonian, mapped ----------
def fermion_terms(bonds=RING):
    """List of (coeff, [(dagger?, mode), ...]) in normal order of application right to left."""
    terms = []
    for i, j in bonds:
        terms += [(-T_HOP, [(True, i), (False, j)]), (-T_HOP, [(True, j), (False, i)])]
    for i, j in [(0, 1), (2, 3)]:
        terms.append((U_INT, [(True, i), (False, i), (True, j), (False, j)]))
    for j, e in enumerate(EPS):
        terms.append((e, [(True, j), (False, j)]))
    return terms


def map_hamiltonian(creation, bonds=RING) -> dict:
    """creation(j) -> Pauli sum of a_j^dag. Returns the qubit Hamiltonian as {label: coeff}."""
    total = {}
    for coeff, ops in fermion_terms(bonds):
        prod = {"I" * N: 1.0}
        for is_dag, mode in ops:
            op = creation(mode) if is_dag else dagger(creation(mode))
            prod = pauli_mul(prod, op)
        total = pauli_add(total, scale(prod, coeff))
    return total


# ---------- classical references ----------
_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def pauli_matrix(s: dict) -> np.ndarray:
    out = np.zeros((2 ** N, 2 ** N), dtype=complex)
    for label, c in s.items():
        m = np.array([[1.0]])
        for ch in label:
            m = np.kron(m, _P[ch])
        out += c * m
    return out


def fermion_annihilation(j: int) -> np.ndarray:
    """Direct definition on |n0 n1 n2 n3>: a_j |..1_j..> = (-1)^(n_0 + ... + n_{j-1}) |..0_j..>."""
    m = np.zeros((2 ** N, 2 ** N))
    for bits in itertools.product([0, 1], repeat=N):
        if bits[j] == 1:
            new = list(bits)
            new[j] = 0
            src, dst = int("".join(map(str, bits)), 2), int("".join(map(str, new)), 2)
            m[dst, src] = (-1) ** sum(bits[:j])
    return m


def fermion_hamiltonian(bonds=RING) -> np.ndarray:
    a = [fermion_annihilation(j) for j in range(N)]
    h = np.zeros((2 ** N, 2 ** N))
    for coeff, ops in fermion_terms(bonds):
        m = np.eye(2 ** N)
        for is_dag, mode in ops:
            m = m @ (a[mode].T if is_dag else a[mode])
        h += coeff * m
    return h


def occupation_energy(occ: str, bonds=RING) -> float:
    v = np.zeros(2 ** N)
    v[int(occ, 2)] = 1
    return float(v @ fermion_hamiltonian(bonds) @ v)
