"""L3-12 Mid-circuit measurement + feed-forward (PennyLane).
m = qml.measure(0); qml.cond(m == 1, qml.PauliX)(wires=...). Return qml.sample(op=m) for the mid result.
"""
import math

import numpy as np
import pennylane as qml


def run(theta: float, shots: int = 2000, seed: int = 42) -> dict[str, int]:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def circuit():
        qml.RY(theta, wires=0)
        m = qml.measure(0)                         # mid-circuit measurement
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


if __name__ == "__main__":
    print("theta | counts 'm f0 f1'              | P(m=1)  expected")
    for theta in (0.0, 1.0, 2.0, 3.14159):
        c = run(theta)
        p1 = sum(v for k, v in c.items() if k[0] == "1") / sum(c.values())
        print(f"{theta:.2f}  | {str(dict(sorted(c.items()))):29} | {p1:.3f}   {math.sin(theta / 2) ** 2:.3f}")
