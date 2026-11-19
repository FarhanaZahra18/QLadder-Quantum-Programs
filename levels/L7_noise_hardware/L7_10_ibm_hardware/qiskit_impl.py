"""L7-10 Run on IBM hardware (Qiskit): the Bell circuit, its ideal distribution, and the saved real run.

run_on_ibm.py sends this circuit to a real QPU once. Here the ideal probabilities come from Statevector
and the hardware probabilities from hardware_counts.json (q0-first).
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def bell() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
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


if __name__ == "__main__":
    print(build_circuit().draw())
    r = report()
    print("ideal (q0-first):", r["ideal"])
    if r["run"] is None:
        print("no hardware run saved yet: run run_on_ibm.py once")
    else:
        print("hardware:", r["run"]["backend"], "| job", r["run"]["job_id"], "|", r["run"]["date_utc"], "UTC")
        print("hardware probabilities:", {b: round(v, 4) for b, v in r["hardware"].items()})
        print("distance from ideal (TVD):", round(r["tvd"], 4))
