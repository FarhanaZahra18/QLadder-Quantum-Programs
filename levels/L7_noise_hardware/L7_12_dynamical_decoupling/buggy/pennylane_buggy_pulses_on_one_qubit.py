"""L7-12 BUGGY (pennylane): pulses_on_one_qubit.

The DD pulses are applied to q0 only. Then one qubit's phase is still left over, so the Bell fidelity
still decays (more slowly than without DD). If only the other qubit is noisy, the bug is invisible.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)
PULSED = (0,)                                      # BUG: DD pulses on q0 only


@qml.qnode(dev)
def _idle(t, d0, d1, dd):
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
    segs = common.segments(t, dd)
    for k, s in enumerate(segs):
        qml.RZ(d0 * s, wires=0)
        qml.RZ(d1 * s, wires=1)
        if k < len(segs) - 1:
            for q in PULSED:
                qml.PauliX(wires=q)
    qml.CNOT(wires=[0, 1])
    qml.Hadamard(wires=0)
    return qml.probs(wires=[0, 1])


def fidelity(t, d0, d1, dd) -> float:
    return float(_idle(t, d0, d1, dd)[0])


def curves() -> dict:
    return {dd: {t: common.average(fidelity, t, dd) for t in common.TIMES} for dd in (False, True)}

