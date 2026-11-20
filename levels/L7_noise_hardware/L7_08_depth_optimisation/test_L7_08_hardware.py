"""Hardware tests for L7-08 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_08_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_both_circuits_ideally_equal():
    c = hwp.circuits()
    assert hwp.hw.tvd(hwp.hw.ideal_probs(c["before"]), hwp.hw.ideal_probs(c["after"])) < 1e-9


@needs_run
def test_optimised_is_shorter_on_device():
    r = hwp.analyse(RUN)
    assert r["after"]["compiled depth"] < r["before"]["compiled depth"]
    assert r["after"]["compiled cz"] < r["before"]["compiled cz"]


@needs_run
def test_both_close_to_ideal():
    r = hwp.analyse(RUN)
    assert r["before"]["TVD from ideal"] < 0.15
    assert r["after"]["TVD from ideal"] < 0.15
