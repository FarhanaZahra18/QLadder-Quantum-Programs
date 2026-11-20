"""Hardware tests for L2-18 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L2_18_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuits_give_tsirelson_ideally():
    E = {}
    for name, qc in hwp.circuits().items():
        p = hwp.hw.ideal_probs(qc)
        E[name] = p.get("00", 0) + p.get("11", 0) - p.get("01", 0) - p.get("10", 0)
    assert E["a_b"] - E["a_b2"] + E["a2_b"] + E["a2_b2"] == pytest.approx(2 * np.sqrt(2))


@needs_run
def test_violates_classical_bound():
    assert hwp.analyse(RUN)["S"] > 2.2


@needs_run
def test_below_quantum_maximum():
    assert hwp.analyse(RUN)["S"] < 2 * np.sqrt(2) + 0.05          # noise can only lower it (plus shot noise)
