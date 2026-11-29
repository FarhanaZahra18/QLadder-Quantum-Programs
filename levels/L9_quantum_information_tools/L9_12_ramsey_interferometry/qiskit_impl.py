"""L9-12 Ramsey interferometry (Qiskit).

DensityMatrix simulation: H, RZ(DELTA t), phase damping (Kraus), then H (cos quadrature) or S^dagger, H (sin
quadrature). Exact P(1) for every t, binomial shots from a fixed seed, then the DELTA and T2 estimates.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def phase_damping(lam):
    return Kraus([np.array([[1, 0], [0, np.sqrt(1 - lam)]]), np.array([[0, 0], [0, np.sqrt(lam)]])])


def readout(qc: QuantumCircuit, quadrature: str):
    if quadrature == "sin":
        qc.sdg(0)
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


if __name__ == "__main__":
    print(build_circuit().draw())
    pc, ps = fringes()
    print(f"{'t (us)':>7} {'P1 cos':>7} {'P1 sin':>7}")
    for t, a, b in list(zip(common.TIMES, pc, ps))[::3]:
        print(f"{t:7.1f} {a:7.4f} {b:7.4f}")
    d, t2 = sense()
    print(f"exact data:      DELTA = {d:+.4f} rad/us (true {common.DELTA:+}), T2 = {t2:.3f} us (true {common.T2})")
    d, t2 = sense(shots=common.SHOTS)
    print(f"{common.SHOTS} shots/point: DELTA = {d:+.4f} rad/us, T2 = {t2:.3f} us")
    d, _ = sense(delta=-0.5)
    print(f"negative detuning -0.5 -> estimate {d:+.4f}")
