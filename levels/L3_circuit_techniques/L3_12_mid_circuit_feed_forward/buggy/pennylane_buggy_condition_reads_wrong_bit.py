"""L3-12 BUGGY (pennylane): condition_reads_wrong_bit.

The feed-forward condition reads a bit that is always 0, so the correction NEVER runs:
no reset, no copy. If q0 starts in |0> (theta = 0) nothing needed correcting, so it looks fine.
"""
import math

import numpy as np
import pennylane as qml


def run(theta: float, shots: int = 2000, seed: int = 42) -> dict[str, int]:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def circuit():
        qml.RY(theta, wires=0)
        m = qml.measure(1)                         # BUG: measures q1 (still |0>) instead of q0
        qml.cond(m == 1, qml.PauliX)(wires=0)      # reset q0
        qml.cond(m == 1, qml.PauliX)(wires=1)      # copy m into q1
        return qml.sample(op=m), qml.sample(wires=[0, 1])

    mid, final = circuit()
    mid, final = np.asarray(mid).astype(int).ravel(), np.asarray(final).astype(int)
    counts: dict[str, int] = {}
    for m, (f0, f1) in zip(mid, final):
        key = f"{m}{f0}{f1}"
        counts[key] = counts.get(key, 0) + 1
    return counts
