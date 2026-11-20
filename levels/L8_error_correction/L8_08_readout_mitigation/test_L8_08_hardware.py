"""Hardware tests for L8-08 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L8_08_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuit_set():
    c = hwp.circuits()
    assert {"cal_00", "cal_01", "cal_10", "cal_11", "bell", "ry"} <= set(c)
    assert sum(k.startswith("zne_") for k in c) == len(hwp.zne.common.SCALES) * hwp.zne.REPEATS


@needs_run
def test_all_circuits_on_the_same_qubits():
    assert len({tuple(c["physical_qubits"]) for c in RUN["circuits"].values()}) == 1


@needs_run
def test_calibration_matrix_is_sensible():
    full, tens = hwp.calibrations(RUN)
    assert np.allclose(full.sum(axis=0), 1.0)
    assert min(np.diag(full)) > 0.9


@needs_run
def test_mitigation_improves_bell():
    r = hwp.analyse(RUN)["bell"]
    assert abs(r["full"] - r["ideal"]) < abs(r["raw"] - r["ideal"])
    assert abs(r["full"] - r["tensored"]) < 0.03                     # little readout crosstalk on the device


@needs_run
def test_both_methods_together_are_best():
    z = hwp.analyse(RUN)["ZNE"]
    assert abs(z["ZNE + readout"] - z["ideal"]) < abs(z["ZNE only"] - z["ideal"])
    assert abs(z["ZNE + readout"] - z["ideal"]) < abs(z["raw at lambda 1"] - z["ideal"])
