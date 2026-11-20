"""L8-08 on real hardware: calibrate the device's readout, mitigate it, and combine it with ZNE (L8-07).

In one job, on the same two physical qubits:
    calibration  the 4 basis states (full) - the tensored method uses only 00 and 11
    test states  Bell and RY(1.2) RY(0.8)
    ZNE          L8-07's 12-CNOT circuit folded to lambda = 1, 3, 5 (twice each)
ZNE removes gate noise but not readout error; readout mitigation removes readout error but not gate
noise. Together they should land closest to the ideal <Z0 Z1> = -0.904.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 4096
OPTIMIZATION_LEVEL = 0                       # keeps L8-07's folds; trivial layout puts everything on the same qubits
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")
_zspec = importlib.util.spec_from_file_location(
    "l8_07_hw_for_l8_08", Path(__file__).resolve().parent.parent / "L8_07_zero_noise_extrapolation" / "hardware.py")
zne = importlib.util.module_from_spec(_zspec)
_zspec.loader.exec_module(zne)
TESTS = ("bell", "ry")


def circuits() -> dict:
    out = {}
    for name in common.BASIS + TESTS:
        qc = impl.prepare(name)
        qc.measure_all()
        out[("cal_" if name in common.BASIS else "") + name] = qc
    for name, qc in zne.circuits().items():
        if name.startswith("fold_"):
            out["zne_" + name] = qc
    return out


def vec(run, name) -> np.ndarray:
    c = hw.counts(run, name)
    return np.array([hw.prob(c, b) for b in common.BASIS])


def calibrations(run):
    full = np.column_stack([vec(run, f"cal_{b}") for b in common.BASIS])
    zero, one = vec(run, "cal_00"), vec(run, "cal_11")
    mats = [np.column_stack([common.marginal(zero, q), common.marginal(one, q)]) for q in (0, 1)]
    return full, np.kron(mats[0], mats[1])


def analyse(run: dict) -> dict:
    full, tens = calibrations(run)
    out = {"calibration diagonal": dict(zip(common.BASIS, np.diag(full).round(4).tolist()))}
    for name in TESTS:
        q = vec(run, name)
        out[name] = {"ideal": common.zz(impl.true_probs(name)), "raw": common.zz(q),
                     "full": common.zz(impl.mitigate(full, q)), "tensored": common.zz(impl.mitigate(tens, q))}
    raw, mit = [], []
    for s in zne.common.SCALES:
        q = np.mean([vec(run, f"zne_fold_s{s}_r{r}") for r in range(zne.REPEATS)], axis=0)
        raw.append(common.zz(q))
        mit.append(common.zz(impl.mitigate(full, q)))
    out["ZNE"] = {"ideal": zne.ideal(), "raw at lambda 1": raw[0], "readout only": mit[0],
                  "ZNE only": zne.common.richardson(zne.common.SCALES, raw),
                  "ZNE + readout": zne.common.richardson(zne.common.SCALES, mit)}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)
