"""L7-13 on real hardware: cross-entropy benchmarking of 4 real qubits.

The same random circuits as the simulation (depths 1 to 12, 3 circuits each) run on the device. Each
measured distribution is scored against the ideal one: F = 1 means perfect, 0 means pure noise.
Fitting F = A f^d gives the fidelity f of one cycle (4 single-qubit gates and 1 or 2 CZs).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 2048
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")


def circuits() -> dict:
    out = {}
    for d in common.DEPTHS:
        for s in range(common.CIRCUITS_PER_DEPTH):
            qc = impl.random_circuit(d, s)
            qc.measure_all()
            out[f"d{d}_s{s}"] = qc
    return out


def measured(run, name) -> np.ndarray:
    c = hw.counts(run, name)
    return np.array([hw.prob(c, format(k, f"0{common.N_QUBITS}b")) for k in range(common.DIM)])


def analyse(run: dict) -> dict:
    xeb, xeb_reversed = {}, {}
    for d in common.DEPTHS:
        vals, rev = [], []
        for s in range(common.CIRCUITS_PER_DEPTH):
            p = impl.ideal_probs(d, s)
            q = measured(run, f"d{d}_s{s}")
            vals.append(common.xeb(q, p))
            p_rev = p.reshape([2] * common.N_QUBITS).transpose(list(range(common.N_QUBITS))[::-1]).reshape(-1)
            rev.append(common.xeb(q, p_rev))
        xeb[d], xeb_reversed[d] = float(np.mean(vals)), float(np.mean(rev))
    ds = np.array(common.DEPTHS, float)
    slope, icpt = np.polyfit(ds, np.log(np.clip(list(xeb.values()), 1e-3, None)), 1)
    return {"physical qubits": run["circuits"]["d1_s0"]["physical_qubits"], "XEB by depth": xeb,
            "XEB with bit order reversed (wrong)": xeb_reversed, "fidelity per cycle": float(np.exp(slope)),
            "A": float(np.exp(icpt))}


if __name__ == "__main__":
    hw.show(__file__, analyse)
