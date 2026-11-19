"""L7-03 T1 and T2 decay (Cirq). Same Kraus model and experiments as qiskit_impl.py, applied with
cirq.KrausChannel(..., validate=True); cross-check with cirq.amplitude_damp(gamma) then cirq.phase_damp(lam).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def idle_kraus(t, t1=common.T1, t2=common.T2):
    if t2 > 2 * t1:
        raise ValueError("T2 > 2 T1 is unphysical")
    gamma = 1 - np.exp(-t / t1)
    lam = 1 - np.exp(-2 * t / t2 + t / t1)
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


if __name__ == "__main__":
    print(cirq.Circuit([cirq.H(Q), _idle_op(20.0), cirq.H(Q)]))
    f1, f2 = measured_t1_t2()
    print(f"fitted T1 = {f1:.2f} us, T2 = {f2:.2f} us")
    plus = np.full((2, 2), 0.5)
    print("matches cirq.amplitude_damp + cirq.phase_damp at t = 20 us:", np.allclose(idle(plus, 20.0), builtin_idle(plus, 20.0)))
