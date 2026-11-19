"""L7-10 BUGGY (qiskit): missing_cnot.

The CNOT is left out, so the circuit makes |+>|0> instead of a Bell state. P(00) is still 0.5,
but P(11) is 0 and P(10) is 0.5.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def bell() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    pass                                   # BUG: CNOT missing, so no entanglement
    return qc


def build_circuit() -> QuantumCircuit:
    qc = bell()
    qc.measure_all()
    return qc


def ideal_probs() -> dict:
    p = Statevector(bell()).reverse_qargs().probabilities_dict()                  # q0-first
    return {b: float(p.get(b, 0.0)) for b in common.IDEAL}


def report() -> dict:
    run = common.load_hardware()
    out = {"ideal": ideal_probs(), "run": run}
    if run:
        out["hardware"] = common.probs_from_counts(run["counts"])
        out["tvd"] = common.tvd(out["hardware"], out["ideal"])
    return out

