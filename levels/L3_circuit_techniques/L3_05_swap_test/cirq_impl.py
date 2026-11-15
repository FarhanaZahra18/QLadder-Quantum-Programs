"""L3-05 Swap test (Cirq). q0 ancilla, q1 state a, q2 state b.
controlled-SWAP is cirq.CSWAP(ancilla, a, b) (= cirq.FREDKIN). Phase gate P(phi) = ZPowGate(exponent=phi/pi).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(3)


def build_circuit(a=(1.0, 0.5), b=(2.1, -0.4), measure: bool = False) -> cirq.Circuit:
    ops = []
    for q, (theta, phi) in ((Q[1], a), (Q[2], b)):
        ops += [cirq.ry(theta)(q), cirq.ZPowGate(exponent=phi / np.pi)(q)]
    ops += [cirq.H(Q[0]), cirq.CSWAP(Q[0], Q[1], Q[2])]
    ops += [cirq.H(Q[0])]
    if measure:
        ops.append(cirq.measure(Q[0], key="a"))
    return cirq.Circuit(ops)


def p0(a, b) -> float:
    sv = cirq.Simulator().simulate(build_circuit(a, b), qubit_order=Q).final_state_vector
    return float(np.sum(np.abs(sv[:4]) ** 2))      # q0 is the leftmost bit: indices 0-3 have q0 = 0


def estimate_overlap(a, b, shots: int = 4000, seed: int = 42) -> float:
    res = cirq.Simulator(seed=seed).run(build_circuit(a, b, measure=True), repetitions=shots)
    return 2 * res.histogram(key="a").get(0, 0) / shots - 1


if __name__ == "__main__":
    print(build_circuit())
    print("pair            | |<a|b>|^2 | P(0) exact | estimate (4000 shots)")
    for name, (a, b) in common.PAIRS.items():
        print(f"{name:15} | {common.overlap_sq(a, b):9.3f} | {p0(a, b):10.3f} | {estimate_overlap(a, b):.3f}")
