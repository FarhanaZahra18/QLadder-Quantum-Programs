"""L7-13 Random circuits and XEB (PennyLane). Same circuits and scoring as qiskit_impl.py,
single-qubit gates as qml.QubitUnitary, probabilities from qml.probs (q0-first)."""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
WIRES = list(range(common.N_QUBITS))
dev = qml.device("default.qubit", wires=WIRES)


@qml.qnode(dev)
def _probs(depth, seed):
    for c, layer in enumerate(common.random_layers(depth, seed)):
        for q, g in enumerate(layer):
            qml.QubitUnitary(common.GATES[g], wires=q)
        if c < depth:
            for a, b in common.cz_pairs(c):
                qml.CZ(wires=[a, b])
    return qml.probs(wires=WIRES)


def ideal_probs(depth: int, seed: int) -> np.ndarray:
    return np.asarray(_probs(depth, seed))


def xeb_curve(lam=common.LAM, shots=None) -> dict:
    out = {}
    for d in common.DEPTHS:
        vals = []
        for s in range(common.CIRCUITS_PER_DEPTH):
            p = ideal_probs(d, s)
            q = common.noisy_probs(p, d, lam)
            if shots:
                q = common.sample(q, shots, seed=10 * d + s)
            vals.append(common.xeb(q, p))
        out[d] = float(np.mean(vals))
    return out


if __name__ == "__main__":
    exact = xeb_curve()
    for d in common.DEPTHS:
        print(f"depth {d:2}: XEB {exact[d]:.4f}  (expected {(1 - common.LAM) ** d:.4f})")
