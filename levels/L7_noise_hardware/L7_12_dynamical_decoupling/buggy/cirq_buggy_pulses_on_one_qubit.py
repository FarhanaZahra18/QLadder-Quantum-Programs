"""L7-12 BUGGY (cirq): pulses_on_one_qubit.

The DD pulses are applied to q0 only. Then one qubit's phase is still left over, so the Bell fidelity
still decays (more slowly than without DD). If only the other qubit is noisy, the bug is invisible.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
PULSED = (0,)                                      # BUG: DD pulses on q0 only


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

