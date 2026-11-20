"""L7-12 on real hardware, finer scan: the same Bell idle experiment every 5 us from 0 to 100 us.

The first run (hardware.py) suggested that the Bell phase TURNS at a steady rate (fidelity 0.16 at 25 us,
back to 0.5 at 50 us). A finer grid resolves this. Same physical qubits as the first run (0, 1).
Each curve is fitted with  F(t) = c + a exp(-t / tau) cos(2 pi f t + phase):  f is the turning rate.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 1024
INITIAL_LAYOUT = [0, 1]
SCHEDULING = "alap"
first = hw.sibling(__file__, "hardware")
SCAN_TIMES = tuple(range(0, 101, 5))                 # microseconds


def circuits() -> dict:
    return {f"{'dd' if dd else 'free'}_{t}": first.idle(t, dd) for dd in (False, True) for t in SCAN_TIMES}


def fit_oscillation(times, values) -> dict:
    """Grid over frequency f (MHz = 1/us) and decay time tau; c, a cos, a sin by least squares."""
    t, y = np.asarray(times, float), np.asarray(values, float)
    best = None
    for f in np.linspace(0.0, 0.1, 401):
        for tau in np.geomspace(10, 2000, 40):
            env = np.exp(-t / tau)
            m = np.column_stack([np.ones_like(t), env * np.cos(2 * np.pi * f * t), env * np.sin(2 * np.pi * f * t)])
            coef, *_ = np.linalg.lstsq(m, y, rcond=None)
            res = float(np.sum((m @ coef - y) ** 2))
            if best is None or res < best[0]:
                best = (res, f, tau, coef)
    res, f, tau, coef = best
    return {"frequency (kHz)": float(1000 * f), "decay time (us)": float(tau), "offset c": float(coef[0]),
            "amplitude": float(np.hypot(coef[1], coef[2])), "rms residual": float(np.sqrt(res / len(t)))}


def analyse(run: dict) -> dict:
    free = [hw.prob(hw.counts(run, f"free_{t}"), "00") for t in SCAN_TIMES]
    dd = [hw.prob(hw.counts(run, f"dd_{t}"), "00") for t in SCAN_TIMES]
    return {"physical qubits": run["circuits"]["free_0"]["physical_qubits"],
            "no DD": dict(zip(SCAN_TIMES, np.round(free, 4).tolist())), "with DD": dict(zip(SCAN_TIMES, np.round(dd, 4).tolist())),
            "fit no DD": fit_oscillation(SCAN_TIMES, free), "fit with DD": fit_oscillation(SCAN_TIMES, dd)}


if __name__ == "__main__":
    hw.show(__file__, analyse)
