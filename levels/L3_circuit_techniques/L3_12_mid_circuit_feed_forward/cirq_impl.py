"""L3-12 Mid-circuit measurement + feed-forward (Cirq).
cirq.measure(q0, key="m") then gate.with_classical_controls("m").
"""
import math

import cirq

Q = cirq.LineQubit.range(2)


def build_circuit(theta: float = 2.0) -> cirq.Circuit:
    return cirq.Circuit(
        cirq.ry(theta)(Q[0]),
        cirq.measure(Q[0], key="m"),                              # mid-circuit measurement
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


if __name__ == "__main__":
    print(build_circuit())
    print("theta | counts 'm f0 f1'              | P(m=1)  expected")
    for theta in (0.0, 1.0, 2.0, 3.14159):
        c = run(theta)
        p1 = sum(v for k, v in c.items() if k[0] == "1") / sum(c.values())
        print(f"{theta:.2f}  | {str(dict(sorted(c.items()))):29} | {p1:.3f}   {math.sin(theta / 2) ** 2:.3f}")
