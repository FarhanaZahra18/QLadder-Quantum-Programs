"""L5-05 shared pieces. Search space N = 8 (3 qubits, q0-first). M = number of marked items.
G = (2|s><s| - I) . O   (Grover iteration, L4-05/L4-06), built as a matrix.
On the start state |s>, G rotates by 2 theta with sin^2(theta) = M/N, so its eigenphases are
phi = theta/pi and 1 - theta/pi. Phase estimation gives phi, then  M = N sin^2(pi phi)."""
import numpy as np

N_SEARCH = 3
N = 2 ** N_SEARCH

MARKED_SETS = {0: [], 1: ["101"], 2: ["011", "110"], 3: ["001", "010", "111"],
               4: ["000", "011", "101", "110"], 5: ["000", "001", "010", "100", "111"],
               6: ["000", "001", "010", "011", "100", "101"],
               7: ["000", "001", "010", "011", "100", "101", "110"], 8: [format(k, "03b") for k in range(8)]}


def grover_matrix(marked):
    s = np.ones(N) / np.sqrt(N)
    O = np.diag([-1.0 if format(k, "03b") in marked else 1.0 for k in range(N)])
    return (2 * np.outer(s, s) - np.eye(N)) @ O


def m_from_outcome(m: int, t: int) -> float:
    return float(N * np.sin(np.pi * m / 2 ** t) ** 2)
