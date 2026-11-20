"""Hardware tests for L7-05 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_05_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


@needs_run
def test_calibration_matrix_is_sensible():
    r, A = hwp.analyse(RUN)
    assert np.allclose(A.sum(axis=0), 1.0)
    assert min(r["calibration diagonal"].values()) > 0.9


@needs_run
@pytest.mark.parametrize("state", hwp.STATES)
def test_mitigation_helps(state):
    r = hwp.analyse(RUN)[0][state]
    assert r["mitigated distance"] <= r["raw distance"] + 0.005
    assert sum(r["mitigated"]) == pytest.approx(1.0, abs=1e-3)          # values are rounded to 4 decimals


@needs_run
def test_mitigated_01_nearly_exact():
    assert hwp.analyse(RUN)[0]["01"]["mitigated distance"] < 0.02     # a basis state: readout is its only error


@needs_run
def test_all_on_same_qubits():
    assert len({tuple(c["physical_qubits"]) for c in RUN["circuits"].values()}) == 1
