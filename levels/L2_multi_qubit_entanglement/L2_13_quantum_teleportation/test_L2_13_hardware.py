"""Hardware tests for L2-13 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L2_13_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuits_use_feed_forward():
    for qc in hwp.circuits().values():
        assert "if_else" in qc.count_ops()


@needs_run
@pytest.mark.parametrize("name", list(hwp.CASES))
def test_bob_reads_zero(name):
    assert hwp.analyse(RUN)[name]["P(Bob reads 0)"] > 0.8


@needs_run
@pytest.mark.parametrize("name", list(hwp.CASES))
def test_alice_bits_are_random(name):
    assert hwp.analyse(RUN)[name]["Alice m0m1 max deviation from 1/4"] < 0.06
