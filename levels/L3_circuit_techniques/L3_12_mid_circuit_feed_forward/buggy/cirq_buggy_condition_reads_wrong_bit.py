"""L3-12 BUGGY (cirq): condition_reads_wrong_bit.

The feed-forward condition reads a bit that is always 0, so the correction NEVER runs:
no reset, no copy. If q0 starts in |0> (theta = 0) nothing needed correcting, so it looks fine.
"""
import math

import cirq

Q = cirq.LineQubit.range(2)


def build_circuit(theta: float = 2.0) -> cirq.Circuit:
    return cirq.Circuit(
        cirq.ry(theta)(Q[0]),
        cirq.measure(Q[1], key="m"),                              # BUG: measures q1 (still |0>) instead of q0
        cirq.X(Q[0]).with_classical_controls("m"),                # reset q0
        cirq.X(Q[1]).with_classical_controls("m"),                # copy m into q1
        cirq.measure(Q[0], key="f0"),
        cirq.measure(Q[1], key="f1"),
    )


def run(theta: float, shots: int = 2000, seed: int = 42) -> dict[str, int]:
    res = cirq.Simulator(seed=seed).run(build_circuit(theta), repetitions=shots)
    m, f0, f1 = (res.measurements[k][:, 0] for k in ("m", "f0", "f1"))
    counts: dict[str, int] = {}
    for key in (f"{a}{b}{c}" for a, b, c in zip(m, f0, f1)):
        counts[key] = counts.get(key, 0) + 1
    return counts
