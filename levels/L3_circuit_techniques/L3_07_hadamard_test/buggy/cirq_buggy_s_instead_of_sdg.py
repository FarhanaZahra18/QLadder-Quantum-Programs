"""L3-07 BUGGY (cirq): s_instead_of_sdg.

The imaginary-part circuit uses S instead of S-dagger, so Im<psi|U|psi> comes out
with the WRONG SIGN. Real part is untouched; Hermitian U (Z, X, Y: Im = 0) hides it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(U=common.T, psi=common.PSI, imag: bool = False, measure: bool = False) -> cirq.Circuit:
    ops = [cirq.ry(psi[0])(Q[1]), cirq.ZPowGate(exponent=psi[1] / np.pi)(Q[1]), cirq.H(Q[0])]
    if imag:
        ops.append(cirq.S(Q[0]))  # BUG: S instead of S-dagger; flips the sign of the imaginary part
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
