"""L7-12 Dynamical decoupling (Qiskit).

An idle Bell pair under slow (quasi-static) frequency noise, with and without a CPMG-2 sequence of
X pulses on both qubits. The noise is a random RZ during each idle segment; Statevector gives the exact
fidelity for each noise value, and common.average averages over the noise.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
PULSED = (0, 1)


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


if __name__ == "__main__":
    print(build_circuit().draw())
    c = curves()
    print("t (us) | no DD   | model   | CPMG-2 DD")
    for t in common.TIMES:
        print(f"{t:6.0f} | {c[False][t]:.4f}  | {common.model_free(t):.4f}  | {c[True][t]:.4f}")
