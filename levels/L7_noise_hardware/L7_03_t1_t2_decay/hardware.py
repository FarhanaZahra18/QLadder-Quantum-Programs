"""L7-03 on real hardware: measure T1 and T2 of one real qubit.

    T1:    X, wait t, measure           P(1) = exp(-t / T1)
    echo:  H, wait t/2, X, wait t/2, H   P(0) = (1 + exp(-t / T2)) / 2
The echo (X in the middle) cancels slow frequency drifts that would make a plain Ramsey curve oscillate.
The fits are compared with the T1 and T2 that IBM reports for the same qubit (saved with the counts).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np
from qiskit import QuantumCircuit

SHOTS = 4096
SAME_LAYOUT = True
SCHEDULING = "alap"
common = hw.sibling(__file__, "common")
TIMES_US = (0, 25, 50, 100, 200, 300, 400)


def circuits() -> dict:
    out = {}
    for t in TIMES_US:
        qc = QuantumCircuit(1)
        qc.x(0)
        if t:
            qc.delay(t, 0, unit="us")
        qc.measure_all()
        out[f"t1_{t}"] = qc
    for t in TIMES_US:
        qc = QuantumCircuit(1)
        qc.h(0)
        if t:
            qc.delay(t / 2, 0, unit="us")
        qc.x(0)
        if t:
            qc.delay(t / 2, 0, unit="us")
        qc.h(0)
        qc.measure_all()
        out[f"echo_{t}"] = qc
    return out


def analyse(run: dict) -> dict:
    p1 = np.array([1 - hw.prob(hw.counts(run, f"t1_{t}"), "0") for t in TIMES_US])
    p0 = np.array([hw.prob(hw.counts(run, f"echo_{t}"), "0") for t in TIMES_US])
    t = np.array(TIMES_US, dtype=float)
    keep1 = p1 > 0.05
    keep2 = 2 * p0 - 1 > 0.05
    qubit = run["circuits"][f"t1_{TIMES_US[0]}"]["physical_qubits"][0]
    props = run["circuits"][f"t1_{TIMES_US[0]}"]["qubit_properties"][str(qubit)]
    return {"physical qubit": qubit, "P(1) after wait": dict(zip(map(str, TIMES_US), p1.round(4).tolist())),
            "echo P(0)": dict(zip(map(str, TIMES_US), p0.round(4).tolist())),
            "fitted T1 (us)": common.fit_t1(t[keep1], p1[keep1]), "fitted T2 echo (us)": common.fit_t2(t[keep2], p0[keep2]),
            "IBM reported T1 (us)": props["t1_us"], "IBM reported T2 (us)": props["t2_us"],
            "same qubit for all": len({tuple(c["physical_qubits"]) for c in run["circuits"].values()}) == 1}


if __name__ == "__main__":
    hw.show(__file__, analyse)
