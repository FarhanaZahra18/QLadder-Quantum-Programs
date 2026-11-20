"""Hardware tests for L2-06 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L2_06_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuit_ideal():
    assert hwp.hw.ideal_probs(hwp.circuits()["bell"]) == pytest.approx({"00": 0.5, "11": 0.5})


@needs_run
def test_mostly_correlated():
    r = hwp.analyse(RUN)
    assert r["P(01) + P(10)"] < 0.1
    assert abs(r["P(00)"] - r["P(11)"]) < 0.1
    assert r["correlation <ZZ>"] > 0.8


@needs_run
def test_close_to_ideal_but_noisy():
    r = hwp.analyse(RUN)
    assert r["TVD from ideal"] < 0.1
    assert r["P(01) + P(10)"] > 0                     # control: a real device is never perfect
