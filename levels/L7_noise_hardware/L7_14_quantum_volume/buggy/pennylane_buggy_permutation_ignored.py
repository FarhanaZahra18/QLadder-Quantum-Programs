"""L7-14 BUGGY (pennylane): permutation_ignored.

The random permutation is ignored, so every layer pairs the same qubits (0-1, 2-3). Width 2 looks normal,
and the heavy-output test still passes, but qubits 0-1 never interact with 2-3, and with 3 qubits
qubit 2 is never touched.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {n: qml.device("default.qubit", wires=n) for n in common.WIDTHS}


def _circuit(n, seed):
    for perm, unitaries in common.model(n, seed):
        for k, u in enumerate(unitaries):
            a, b = 2 * k, 2 * k + 1                                # BUG: permutation ignored, always the same pairs
            qml.QubitUnitary(u, wires=[a, b])
    return qml.probs(wires=list(range(n)))


QNODES = {n: qml.QNode(_circuit, DEVS[n]) for n in common.WIDTHS}


def ideal_probs(n: int, seed: int) -> np.ndarray:
    return np.asarray(QNODES[n](n, seed))


def hops(n: int, lam=common.LAM) -> list:
    out = []
    for s in range(common.CIRCUITS):
        p = ideal_probs(n, s)
        out.append(common.hop(common.noisy_probs(p, n, lam), p))
    return out


def report(lam=common.LAM) -> dict:
    res = {n: common.passes(hops(n, lam)) for n in common.WIDTHS}
    return {"widths": res, "QV": common.quantum_volume({n: r[2] for n, r in res.items()})}

