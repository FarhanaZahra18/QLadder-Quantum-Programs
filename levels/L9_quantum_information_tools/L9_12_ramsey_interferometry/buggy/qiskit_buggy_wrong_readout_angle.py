"""L9-12 BUGGY (qiskit): wrong_readout_angle.

The sin-quadrature readout rotates by +90 degrees (S) instead of -90 degrees (S^dagger), so it measures
-sin(DELTA t). The estimated detuning has the right size but the wrong sign; the cos fringe and T2 are unaffected.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def phase_damping(lam):
    return Kraus([np.array([[1, 0], [0, np.sqrt(1 - lam)]]), np.array([[0, 0], [0, np.sqrt(lam)]])])


def readout(qc: QuantumCircuit, quadrature: str):
    if quadrature == "sin":
        qc.s(0)                                                   # BUG: S instead of S^dagger
    qc.h(0)


def build_circuit(t=2.0, quadrature="sin", delta=common.DELTA) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.rz(delta * t, 0)
    qc.barrier()                                                  # dephasing happens here (not a gate)
    readout(qc, quadrature)
    qc.measure_all()
    return qc


def p1(t, quadrature, delta=common.DELTA, t2=common.T2) -> float:
    first = QuantumCircuit(1)
    first.h(0)
    first.rz(delta * t, 0)
    rho = DensityMatrix(first).evolve(phase_damping(common.damping(t, t2)))
    second = QuantumCircuit(1)
    readout(second, quadrature)
    return float(rho.evolve(second).probabilities()[1])


def fringes(delta=common.DELTA, t2=common.T2):
    return ([p1(t, "cos", delta, t2) for t in common.TIMES], [p1(t, "sin", delta, t2) for t in common.TIMES])


def sense(delta=common.DELTA, shots=None, seed=common.SEED):
    pc, ps = fringes(delta)
    if shots:
        pc, ps = common.sample(pc, shots, seed), common.sample(ps, shots, seed + 1)
    return common.estimate(pc, ps)
