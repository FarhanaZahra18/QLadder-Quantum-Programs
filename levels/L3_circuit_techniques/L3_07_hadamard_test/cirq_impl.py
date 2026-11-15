"""L3-07 Hadamard test (Cirq). q0 ancilla, q1 system.
Controlled-U: cirq.MatrixGate(U).controlled().on(control, target). S-dagger: cirq.S**-1.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(U=common.T, psi=common.PSI, imag: bool = False, measure: bool = False) -> cirq.Circuit:
    ops = [cirq.ry(psi[0])(Q[1]), cirq.ZPowGate(exponent=psi[1] / np.pi)(Q[1]), cirq.H(Q[0])]
    if imag:
        ops.append((cirq.S ** -1)(Q[0]))
    ops += [cirq.MatrixGate(np.asarray(U)).controlled().on(Q[0], Q[1]), cirq.H(Q[0])]
    if measure:
        ops.append(cirq.measure(Q[0], key="a"))
    return cirq.Circuit(ops)


def _p0(U, psi, imag):
    sv = cirq.Simulator().simulate(build_circuit(U, psi, imag), qubit_order=Q).final_state_vector
    return float(np.sum(np.abs(sv[:2]) ** 2))     # q0 is the leftmost bit: indices 0, 1 have q0 = 0


def expectation(U, psi=common.PSI) -> complex:
    return complex(2 * _p0(U, psi, False) - 1, 2 * _p0(U, psi, True) - 1)


def estimate(U, psi=common.PSI, shots: int = 4000, seed: int = 42) -> complex:
    sim = cirq.Simulator(seed=seed)
    parts = []
    for imag in (False, True):
        res = sim.run(build_circuit(U, psi, imag, measure=True), repetitions=shots)
        parts.append(2 * res.histogram(key="a").get(0, 0) / shots - 1)
    return complex(*parts)


if __name__ == "__main__":
    print(build_circuit(imag=True))
    print("U        | expected <psi|U|psi> | Hadamard test (exact) | estimate (4000 shots)")
    for name, U in common.UNITARIES.items():
        e, h, s = common.expected(U), expectation(U), estimate(U)
        print(f"{name:8} | {e.real:+.3f} {e.imag:+.3f}i       | {h.real:+.3f} {h.imag:+.3f}i        | {s.real:+.3f} {s.imag:+.3f}i")
