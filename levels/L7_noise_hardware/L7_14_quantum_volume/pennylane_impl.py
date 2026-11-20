"""L7-14 Quantum Volume (PennyLane). Same model circuits and pass rule as qiskit_impl.py;
two-qubit unitaries as qml.QubitUnitary, probabilities from qml.probs (q0-first)."""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {n: qml.device("default.qubit", wires=n) for n in common.WIDTHS}


def _circuit(n, seed):
    for perm, unitaries in common.model(n, seed):
        for k, u in enumerate(unitaries):
            a, b = perm[2 * k], perm[2 * k + 1]                    # pair from the random permutation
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


if __name__ == "__main__":
    r = report()
    for n, (mean, se, ok) in r["widths"].items():
        print(f"width {n}: HOP {mean:.3f} +- {2 * se:.3f} -> {'pass' if ok else 'fail'}")
    print("Quantum Volume:", r["QV"])
