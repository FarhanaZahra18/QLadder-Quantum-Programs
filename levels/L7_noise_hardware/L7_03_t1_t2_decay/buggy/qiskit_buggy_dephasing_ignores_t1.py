"""L7-03 BUGGY (qiskit): dephasing_ignores_t1.

The phase-damping strength is computed from T2 alone, forgetting that amplitude damping already shrinks
the coherence by exp(-t / 2T1). Coherence then decays with 1/T2 + 1/(2 T1), so the measured T2 is too short.
The T1 experiment is unaffected, and with a very long T1 the error disappears. Every channel is still valid.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, Operator
from qiskit_aer.noise import thermal_relaxation_error

_spec = importlib.util.spec_from_file_location("l7_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def idle_kraus(t, t1=common.T1, t2=common.T2):
    if t2 > 2 * t1:
        raise ValueError("T2 > 2 T1 is unphysical")
    gamma = 1 - np.exp(-t / t1)
    lam = 1 - np.exp(-2 * t / t2)                     # BUG: ignores that amplitude damping already dephases
    amp = [np.array([[1, 0], [0, np.sqrt(1 - gamma)]]), np.array([[0, np.sqrt(gamma)], [0, 0]])]
    phase = [np.array([[1, 0], [0, np.sqrt(1 - lam)]]), np.array([[0, 0], [0, np.sqrt(lam)]])]
    return [p @ a for p in phase for a in amp]


def idle(rho: DensityMatrix, t, t1=common.T1, t2=common.T2) -> DensityMatrix:
    return rho.evolve(Kraus(idle_kraus(t, t1, t2)))


def builtin_idle(rho: DensityMatrix, t, t1=common.T1, t2=common.T2) -> DensityMatrix:
    return rho.evolve(thermal_relaxation_error(t1, t2, t).to_quantumchannel())


def build_circuit():
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.delay(20, 0, unit="us")
    qc.h(0)
    return qc


def t1_experiment(t, t1=common.T1, t2=common.T2) -> float:
    qc = QuantumCircuit(1)
    qc.x(0)
    rho = idle(DensityMatrix.from_instruction(qc), t, t1, t2)
    return float(np.real(rho.data[1, 1]))


def ramsey(t, t1=common.T1, t2=common.T2) -> float:
    h = Operator.from_label("H")
    rho = DensityMatrix.from_label("0").evolve(h)
    rho = idle(rho, t, t1, t2).evolve(h)
    return float(np.real(rho.data[0, 0]))


def measured_t1_t2(t1=common.T1, t2=common.T2):
    p1 = [t1_experiment(t, t1, t2) for t in common.TIMES]
    p0 = [ramsey(t, t1, t2) for t in common.TIMES]
    return common.fit_t1(common.TIMES, p1), common.fit_t2(common.TIMES, p0)

