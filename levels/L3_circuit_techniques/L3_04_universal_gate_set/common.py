"""L3-04 shared NumPy helpers (framework-independent).

* distance(U, V): 0 when U = V up to a global phase, 1 when orthogonal.
* best_ht_word(target, max_len): search over words in {H, T} for the closest match
  to a 1-qubit unitary. {H, T} can only APPROXIMATE most rotations, but the error
  falls as words get longer (Solovay-Kitaev finds such words efficiently).
"""
import numpy as np

H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
T = np.diag([1, np.exp(1j * np.pi / 4)])


def distance(U, V) -> float:
    U, V = np.asarray(U), np.asarray(V)
    return float(max(0.0, 1 - abs(np.trace(U.conj().T @ V)) / U.shape[0]))


def same_classical_action(U, V) -> bool:
    """True if U and V send every basis state to the same basis state (phases ignored)."""
    return bool(np.allclose(np.abs(np.asarray(U)), np.abs(np.asarray(V)), atol=1e-9))


def rz(theta: float):
    return np.diag([np.exp(-1j * theta / 2), np.exp(1j * theta / 2)])


def _key(U):
    """Same key for unitaries equal up to global phase."""
    k = np.argmax(np.abs(U.ravel()))
    return tuple(np.round((U * np.exp(-1j * np.angle(U.ravel()[k]))).ravel(), 8))


def best_ht_word(target, max_len: int):
    """(word, error) of the best {H, T} word with length <= max_len. Word is in time order."""
    seen = {_key(np.eye(2))}
    layer = [("", np.eye(2))]
    best = ("", distance(np.eye(2), target))
    for _ in range(max_len):
        nxt = []
        for word, U in layer:
            for name, G in (("H", H), ("T", T)):
                W = G @ U
                k = _key(W)
                if k in seen:
                    continue                      # already reached by a shorter word
                seen.add(k)
                nxt.append((word + name, W))
                err = distance(W, target)
                if err < best[1] - 1e-12:
                    best = (word + name, err)
        layer = nxt
    return best
