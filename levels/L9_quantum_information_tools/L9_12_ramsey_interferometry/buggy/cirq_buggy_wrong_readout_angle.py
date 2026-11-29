"""L9-12 BUGGY (cirq): wrong_readout_angle.

The sin-quadrature readout rotates by +90 degrees (S) instead of -90 degrees (S^dagger), so it measures
-sin(DELTA t). The estimated detuning has the right size but the wrong sign; the cos fringe and T2 are unaffected.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def readout(quadrature: str):
    return ([cirq.S(Q)] if quadrature == "sin" else []) + [cirq.H(Q)]   # BUG: S instead of S**-1


def build_circuit(t=2.0, quadrature="sin", delta=common.DELTA) -> cirq.Circuit:
    return cirq.Circuit([cirq.H(Q), cirq.rz(delta * t).on(Q), cirq.phase_damp(common.damping(t)).on(Q)]
                        + readout(quadrature) + [cirq.measure(Q, key="m")])


def p1(t, quadrature, delta=common.DELTA, t2=common.T2) -> float:
    c = cirq.Circuit([cirq.H(Q), cirq.rz(delta * t).on(Q), cirq.phase_damp(common.damping(t, t2)).on(Q)]
                     + readout(quadrature))
    return float(np.real(SIM.simulate(c, qubit_order=[Q]).final_density_matrix[1, 1]))


def fringes(delta=common.DELTA, t2=common.T2):
    return ([p1(t, "cos", delta, t2) for t in common.TIMES], [p1(t, "sin", delta, t2) for t in common.TIMES])


def sense(delta=common.DELTA, shots=None, seed=common.SEED):
    pc, ps = fringes(delta)
    if shots:
        pc, ps = common.sample(pc, shots, seed), common.sample(ps, shots, seed + 1)
    return common.estimate(pc, ps)
