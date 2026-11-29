"""L9-10 shared data: Clifford circuits and stabilizer (tableau) simulation, Gottesman-Knill.

A stabilizer state of n qubits is fixed by n commuting Pauli strings with signs (its stabilizers).
Clifford gates (H, S, CNOT) map Pauli strings to Pauli strings, so a simulator only needs to update an
n x 2n bit table plus n sign bits per gate: O(n) work per gate instead of a 2^n state vector.
Update rules for each row (x = X bit, z = Z bit, r = sign bit) at qubit q (control a, target b):
    H : r ^= x z;  swap x and z                 (X <-> Z, Y -> -Y)
    S : r ^= x z;  z ^= x                       (X -> Y, Y -> -X)
    CX: r ^= x_a z_b (x_b ^ z_a ^ 1);  x_b ^= x_a;  z_a ^= z_b
Measuring Z on qubit k is deterministic iff no stabilizer has X or Y there; the outcome is the sign of the
product of stabilizers equal to +-Z_k. This file has the Pauli algebra; the update rules are in each impl.
"""
import numpy as np

N = 10
_MUL = {("I", p): (p, 1) for p in "IXYZ"}
_MUL.update({(p, "I"): (p, 1) for p in "IXYZ"})
_MUL.update({(p, p): ("I", 1) for p in "XYZ"})
_MUL.update({("X", "Y"): ("Z", 1j), ("Y", "Z"): ("X", 1j), ("Z", "X"): ("Y", 1j),
             ("Y", "X"): ("Z", -1j), ("Z", "Y"): ("X", -1j), ("X", "Z"): ("Y", -1j)})


def random_ops(n=N, gates=80, seed=4, use_s=True):
    rng = np.random.default_rng(seed)
    kinds = ["h", "s", "cx"] if use_s else ["h", "cx"]
    ops = []
    for _ in range(gates):
        k = kinds[rng.integers(len(kinds))]
        if k == "cx":
            a, b = rng.choice(n, size=2, replace=False)
            ops.append(("cx", int(a), int(b)))
        else:
            ops.append((k, int(rng.integers(n))))
    return ops


CIRCUITS = {
    "ghz": [("h", 0)] + [("cx", k, k + 1) for k in range(N - 1)],
    "no_s": random_ops(use_s=False, seed=9),
    "plus_i": [g for q in range(N) for g in (("h", q), ("s", q))],                     # |+i> on every qubit
    "minus": [g for q in range(N) for g in (("h", q), ("s", q), ("s", q))],            # |-> on every qubit
    "flips": [g for q in range(0, N, 2) for g in (("h", q), ("s", q), ("s", q), ("h", q))]   # X = H S S H
             + [("cx", q, q + 1) for q in range(0, N, 2)],                                # |11 11 11 11 11>
    "random": random_ops(),
    "random_2": random_ops(seed=12, gates=120),
}


def to_label(x_row, z_row, r) -> str:
    chars = "".join("IXZY"[int(x) + 2 * int(z)] for x, z in zip(x_row, z_row))
    return ("-" if r else "+") + chars


def multiply(a: str, b: str) -> str:
    """Product of two signed Pauli strings ('+XZ...', q0 first); must be Hermitian (commuting factors)."""
    phase = (-1 if a[0] == "-" else 1) * (-1 if b[0] == "-" else 1)
    out = []
    for p, q in zip(a[1:], b[1:]):
        c, ph = _MUL[(p, q)]
        out.append(c)
        phase *= ph
    assert abs(phase.imag) < 1e-12, "factors do not commute"
    return ("+" if phase.real > 0 else "-") + "".join(out)


def _bits(label):
    s = label[1:]
    return np.array([c in "XY" for c in s] + [c in "ZY" for c in s], dtype=bool)


def canonical(labels) -> tuple:
    """Row-reduced form of the stabilizer group (unique), signs included."""
    rows = list(labels)
    n = len(rows[0]) - 1
    r = 0
    for col in range(2 * n):
        piv = next((i for i in range(r, len(rows)) if _bits(rows[i])[col]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and _bits(rows[i])[col]:
                rows[i] = multiply(rows[i], rows[r])
        r += 1
    return tuple(rows)


def z_outcome(labels, k: int):
    """0 or 1 if measuring Z on qubit k is deterministic, None if random."""
    if any(l[1 + k] in "XY" for l in labels):
        return None
    rows = canonical(labels)
    target = _bits("+" + "I" * k + "Z" + "I" * (len(rows[0]) - 2 - k))
    prod = "+" + "I" * (len(rows[0]) - 1)
    cur = target.copy()
    for row in rows:
        b = _bits(row)
        piv = int(np.argmax(b))
        if cur[piv]:
            cur ^= b
            prod = multiply(prod, row)
    assert not cur.any()
    return 0 if prod[0] == "+" else 1


def pauli_matrix(label: str) -> np.ndarray:
    m = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}
    out = np.array([[1.0]])
    for c in label[1:]:
        out = np.kron(out, m[c])
    return (-1 if label[0] == "-" else 1) * out
