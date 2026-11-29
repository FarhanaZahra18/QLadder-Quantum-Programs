"""L9-12 Ramsey interferometry (Cirq).

Same sequence as qiskit_impl.py with cirq.DensityMatrixSimulator: H, rz, cirq.phase_damp, then the readout
(S**-1 for the sin quadrature) and H.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def readout(quadrature: str):
    return ([cirq.S(Q) ** -1] if quadrature == "sin" else []) + [cirq.H(Q)]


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


if __name__ == "__main__":
    for shots in (None, common.SHOTS):
        d, t2 = sense(shots=shots)
        print(f"{'exact' if shots is None else f'{shots} shots'}: DELTA = {d:+.4f} rad/us, T2 = {t2:.3f} us")
