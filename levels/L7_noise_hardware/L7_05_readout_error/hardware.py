"""L7-05 on real hardware: the device's real readout error, calibrated and mitigated.

Prepare 00, 01, 10, 11 and measure: each result is one column of the calibration matrix A. Then measure
the Bell, 01 and RY states and correct them with A^-1. All circuits use the same two physical qubits,
because calibration only describes the qubits it was measured on.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 4096
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")
STATES = ("bell", "01", "ry")


def circuits() -> dict:
    out = {}
    for b in common.BASIS:
        qc = impl.prepare(b)
        qc.measure_all()
        out[f"cal_{b}"] = qc
    for s in STATES:
        qc = impl.prepare(s)
        qc.measure_all()
        out[f"state_{s}"] = qc
    return out


def vec(c: dict) -> np.ndarray:
    return np.array([hw.prob(c, b) for b in common.BASIS])


def analyse(run: dict) -> dict:
    A = np.column_stack([vec(hw.counts(run, f"cal_{b}")) for b in common.BASIS])
    out = {"calibration diagonal": dict(zip(common.BASIS, np.diag(A).round(4).tolist()))}
    for q in (0, 1):
        zero = hw.marginal(hw.counts(run, "cal_00"), [q])
        one = hw.marginal(hw.counts(run, "cal_11"), [q])
        out[f"q{q} P(read 1 | 0), P(read 0 | 1)"] = [round(hw.prob(zero, "1"), 4), round(hw.prob(one, "0"), 4)]
    for s in STATES:
        raw = vec(hw.counts(run, f"state_{s}"))
        mit = common.mitigate(A, raw)
        ideal = common.IDEAL[s]
        out[s] = {"raw distance": float(0.5 * np.abs(raw - ideal).sum()),
                  "mitigated distance": float(0.5 * np.abs(mit - ideal).sum()), "mitigated": mit.round(4).tolist()}
    return out, A


def analyse_summary(run: dict) -> dict:
    return analyse(run)[0]


if __name__ == "__main__":
    hw.show(__file__, analyse_summary)
