"""L7-03 BUGGY (pennylane): dephasing_ignores_t1.

The phase-damping strength is computed from T2 alone, forgetting that amplitude damping already shrinks
the coherence by exp(-t / 2T1). Coherence then decays with 1/T2 + 1/(2 T1), so the measured T2 is too short.
The T1 experiment is unaffected, and with a very long T1 the error disappears. Every channel is still valid.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)


def idle_kraus(t, t1=common.T1, t2=common.T2):
    if t2 > 2 * t1:
        raise ValueError("T2 > 2 T1 is unphysical")
    gamma = 1 - np.exp(-t / t1)
    lam = 1 - np.exp(-2 * t / t2)                     # BUG: ignores that amplitude damping already dephases
    amp = [np.array([[1, 0], [0, np.sqrt(1 - gamma)]]), np.array([[0, np.sqrt(gamma)], [0, 0]])]
    phase = [np.array([[1, 0], [0, np.sqrt(1 - lam)]]), np.array([[0, 0], [0, np.sqrt(lam)]])]
    return [p @ a for p in phase for a in amp]


@qml.qnode(dev)
def _t1(t, t1, t2):
    qml.PauliX(wires=0)
    qml.QubitChannel(idle_kraus(t, t1, t2), wires=0)
    return qml.probs(wires=0)


@qml.qnode(dev)
def _ramsey(t, t1, t2):
    qml.Hadamard(wires=0)
    qml.QubitChannel(idle_kraus(t, t1, t2), wires=0)
    qml.Hadamard(wires=0)
    return qml.probs(wires=0)


@qml.qnode(dev)
def _idle_rho(rho, t, builtin):
    qml.QubitDensityMatrix(rho, wires=0)
    if builtin:
        qml.ThermalRelaxationError(0.0, common.T1, common.T2, t, wires=0)
    else:
        qml.QubitChannel(idle_kraus(t), wires=0)
    return qml.density_matrix(wires=0)


def t1_experiment(t, t1=common.T1, t2=common.T2) -> float:
    return float(_t1(t, t1, t2)[1])


def ramsey(t, t1=common.T1, t2=common.T2) -> float:
    return float(_ramsey(t, t1, t2)[0])


def idle(rho, t):
    return np.asarray(_idle_rho(rho, t, False))


def builtin_idle(rho, t):
    return np.asarray(_idle_rho(rho, t, True))


def measured_t1_t2(t1=common.T1, t2=common.T2):
    p1 = [t1_experiment(t, t1, t2) for t in common.TIMES]
    p0 = [ramsey(t, t1, t2) for t in common.TIMES]
    return common.fit_t1(common.TIMES, p1), common.fit_t2(common.TIMES, p0)

