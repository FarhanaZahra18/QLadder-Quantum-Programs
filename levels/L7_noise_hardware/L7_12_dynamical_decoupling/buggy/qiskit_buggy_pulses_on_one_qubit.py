"""L7-12 BUGGY (qiskit): pulses_on_one_qubit.

The DD pulses are applied to q0 only. Then one qubit's phase is still left over, so the Bell fidelity
still decays (more slowly than without DD). If only the other qubit is noisy, the bug is invisible.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
PULSED = (0,)                                      # BUG: DD pulses on q0 only


def idle_circuit(t, d0, d1, dd) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)                                    # Bell state
    segs = common.segments(t, dd)
    for k, s in enumerate(segs):
        qc.rz(d0 * s, 0)                           # noise while idling for time s
        qc.rz(d1 * s, 1)
        if k < len(segs) - 1:
            qc.x(PULSED)                           # DD pulse on both qubits
    qc.cx(0, 1)                                    # undo the Bell preparation
    qc.h(0)
    return qc


def build_circuit() -> QuantumCircuit:
    return idle_circuit(20.0, 0.05, -0.03, True)


def fidelity(t, d0, d1, dd) -> float:
    return float(Statevector(idle_circuit(t, d0, d1, dd)).probabilities()[0])          # P(00)


def curves() -> dict:
    return {dd: {t: common.average(fidelity, t, dd) for t in common.TIMES} for dd in (False, True)}

