"""L7-12 Dynamical decoupling (Cirq). Same circuit, noise and averaging as qiskit_impl.py.

Cirq has no built-in DD pass; the pulses are inserted by hand (as here). Qiskit has PadDynamicalDecoupling
for real backends, used in hardware.py.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
PULSED = (0, 1)


def idle_circuit(t, d0, d1, dd) -> cirq.Circuit:
    ops = [cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])]
    segs = common.segments(t, dd)
    for k, s in enumerate(segs):
        ops += [cirq.rz(d0 * s).on(Q[0]), cirq.rz(d1 * s).on(Q[1])]
        if k < len(segs) - 1:
            ops += [cirq.X(Q[q]) for q in PULSED]
    ops += [cirq.CNOT(Q[0], Q[1]), cirq.H(Q[0])]
    return cirq.Circuit(ops)


def fidelity(t, d0, d1, dd) -> float:
    psi = SIM.simulate(idle_circuit(t, d0, d1, dd), qubit_order=Q).final_state_vector
    return float(abs(psi[0]) ** 2)


def curves() -> dict:
    return {dd: {t: common.average(fidelity, t, dd) for t in common.TIMES} for dd in (False, True)}


if __name__ == "__main__":
    print(idle_circuit(20.0, 0.05, -0.03, True))
    c = curves()
    for t in common.TIMES:
        print(f"t = {t:4.0f} us: no DD {c[False][t]:.4f} (model {common.model_free(t):.4f}) | DD {c[True][t]:.4f}")
