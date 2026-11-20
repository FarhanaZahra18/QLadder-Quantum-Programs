"""Hardware tests for L7-14 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_14_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_hardware_circuit_count():
    c = hwp.circuits()
    assert len(c) == len(hwp.common.WIDTHS) * hwp.common.CIRCUITS


@needs_run
def test_hop_between_noise_and_ideal():
    for n, w in hwp.analyse(RUN)["widths"].items():
        assert 0.55 < w["mean HOP"] < 0.9, n                   # 0.5 = pure noise, about 0.85 = ideal


@needs_run
def test_quantum_volume_at_least_4():
    assert hwp.analyse(RUN)["QV"] >= 4
