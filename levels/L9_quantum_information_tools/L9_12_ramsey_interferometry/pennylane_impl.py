"""L9-12 Ramsey interferometry (PennyLane).

Same sequence as qiskit_impl.py on default.mixed: qml.Hadamard, qml.RZ, qml.PhaseDamping, then the readout
(qml.adjoint(qml.S) for the sin quadrature) and qml.probs.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def readout(quadrature: str):
    if quadrature == "sin":
        qml.adjoint(qml.S(wires=0))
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


if __name__ == "__main__":
    for shots in (None, common.SHOTS):
        d, t2 = sense(shots=shots)
        print(f"{'exact' if shots is None else f'{shots} shots'}: DELTA = {d:+.4f} rad/us, T2 = {t2:.3f} us")
