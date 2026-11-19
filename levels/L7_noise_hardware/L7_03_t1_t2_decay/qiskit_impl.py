"""L7-03 T1 and T2 decay (Qiskit).

Model an idle qubit with amplitude damping (T1) followed by phase damping (the part of T2 not already
caused by T1), written as Kraus operators. Run the two standard experiments, T1 decay and a Ramsey
sequence, and fit T1 and T2 back from the curves. Cross-check with Aer's thermal_relaxation_error.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, Operator
from qiskit_aer.noise import thermal_relaxation_error

_spec = importlib.util.spec_from_file_location("l7_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def idle_kraus(t, t1=common.T1, t2=common.T2):
    if t2 > 2 * t1:
        raise ValueError("T2 > 2 T1 is unphysical")
    gamma = 1 - np.exp(-t / t1)
    lam = 1 - np.exp(-2 * t / t2 + t / t1)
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


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"set T1 = {common.T1} us, T2 = {common.T2} us")
    print("t (us) | T1 exp: P(1) | Ramsey: P(0) | classical P(1), P(0)")
    for t in common.TIMES[::2]:
        print(f"{t:6.0f} | {t1_experiment(t):.4f}       | {ramsey(t):.4f}       | "
              f"{common.classical_p1(t):.4f}, {common.classical_ramsey_p0(t):.4f}")
    f1, f2 = measured_t1_t2()
    print(f"fitted T1 = {f1:.2f} us, T2 = {f2:.2f} us")
    rho = DensityMatrix.from_label("+")
    print("matches Aer thermal_relaxation_error at t = 20 us:", np.allclose(idle(rho, 20).data, builtin_idle(rho, 20).data))
    try:
        idle_kraus(10, t1=50, t2=120)
    except ValueError as err:
        print("T1 = 50, T2 = 120:", err)
