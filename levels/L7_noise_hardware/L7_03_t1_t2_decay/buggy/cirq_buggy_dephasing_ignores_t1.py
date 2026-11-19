"""L7-03 BUGGY (cirq): dephasing_ignores_t1.

The phase-damping strength is computed from T2 alone, forgetting that amplitude damping already shrinks
the coherence by exp(-t / 2T1). Coherence then decays with 1/T2 + 1/(2 T1), so the measured T2 is too short.
The T1 experiment is unaffected, and with a very long T1 the error disappears. Every channel is still valid.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def idle_kraus(t, t1=common.T1, t2=common.T2):
    if t2 > 2 * t1:
        raise ValueError("T2 > 2 T1 is unphysical")
    gamma = 1 - np.exp(-t / t1)
    lam = 1 - np.exp(-2 * t / t2)                     # BUG: ignores that amplitude damping already dephases
    amp = [np.array([[1, 0], [0, np.sqrt(1 - gamma)]]), np.array([[0, np.sqrt(gamma)], [0, 0]])]
    phase = [np.array([[1, 0], [0, np.sqrt(1 - lam)]]), np.array([[0, 0], [0, np.sqrt(lam)]])]
    return [p @ a for p in phase for a in amp]


def _idle_op(t, t1=common.T1, t2=common.T2):
    return cirq.KrausChannel(idle_kraus(t, t1, t2), validate=True).on(Q)


def _rho(ops, initial=None) -> np.ndarray:
    return SIM.simulate(cirq.Circuit(ops), qubit_order=[Q], initial_state=initial).final_density_matrix


def t1_experiment(t, t1=common.T1, t2=common.T2) -> float:
    return float(np.real(_rho([cirq.X(Q), _idle_op(t, t1, t2)])[1, 1]))


def ramsey(t, t1=common.T1, t2=common.T2) -> float:
    return float(np.real(_rho([cirq.H(Q), _idle_op(t, t1, t2), cirq.H(Q)])[0, 0]))


def idle(rho, t):
    return _rho([_idle_op(t)], np.asarray(rho, dtype=np.complex128))


def builtin_idle(rho, t):
    gamma = 1 - np.exp(-t / common.T1)
    lam = 1 - np.exp(-2 * t / common.T2 + t / common.T1)
    return _rho([cirq.amplitude_damp(gamma).on(Q), cirq.phase_damp(lam).on(Q)], np.asarray(rho, dtype=np.complex128))


def measured_t1_t2(t1=common.T1, t2=common.T2):
    p1 = [t1_experiment(t, t1, t2) for t in common.TIMES]
    p0 = [ramsey(t, t1, t2) for t in common.TIMES]
    return common.fit_t1(common.TIMES, p1), common.fit_t2(common.TIMES, p0)

