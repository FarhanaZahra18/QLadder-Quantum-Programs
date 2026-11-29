"""L9-12 BUGGY (pennylane): wrong_readout_angle.

The sin-quadrature readout rotates by +90 degrees (S) instead of -90 degrees (S^dagger), so it measures
-sin(DELTA t). The estimated detuning has the right size but the wrong sign; the cos fringe and T2 are unaffected.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def readout(quadrature: str):
    if quadrature == "sin":
        qml.S(wires=0)                                            # BUG: S instead of S^dagger
    qml.Hadamard(wires=0)


@qml.qnode(qml.device("default.mixed", wires=1))
def _probs(t, quadrature, delta, lam):
    qml.Hadamard(wires=0)
    qml.RZ(delta * t, wires=0)
    qml.PhaseDamping(lam, wires=0)
    readout(quadrature)
    return qml.probs(wires=0)


def p1(t, quadrature, delta=common.DELTA, t2=common.T2) -> float:
    return float(_probs(t, quadrature, delta, common.damping(t, t2))[1])


def fringes(delta=common.DELTA, t2=common.T2):
    return ([p1(t, "cos", delta, t2) for t in common.TIMES], [p1(t, "sin", delta, t2) for t in common.TIMES])


def sense(delta=common.DELTA, shots=None, seed=common.SEED):
    pc, ps = fringes(delta)
    if shots:
        pc, ps = common.sample(pc, shots, seed), common.sample(ps, shots, seed + 1)
    return common.estimate(pc, ps)
