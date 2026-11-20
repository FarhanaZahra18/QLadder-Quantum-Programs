"""Hardware tests for L7-07 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_07_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_relabelling_ideally_recovers_program():
    _, layout = hwp.common.route()
    ideal = hwp.hw.ideal_probs(hwp.circuits()["original"])
    routed = hwp.hw.ideal_probs(hwp.circuits()["routed"])
    relabelled = hwp.relabel({k: v * 10 ** 6 for k, v in routed.items()}, layout)
    assert hwp.hw.tvd(hwp.hw.probs(relabelled), ideal) < 1e-6
    assert hwp.hw.tvd(routed, ideal) > 0.2                               # control: forgetting the layout is wrong


@needs_run
def test_both_close_to_ideal():
    r = hwp.analyse(RUN)
    assert r["TVD original vs ideal"] < 0.15
    assert r["TVD routed (relabelled) vs ideal"] < 0.2


@needs_run
def test_forgetting_layout_is_caught_on_hardware():
    r = hwp.analyse(RUN)
    assert r["TVD routed (NOT relabelled) vs ideal"] > 0.2
