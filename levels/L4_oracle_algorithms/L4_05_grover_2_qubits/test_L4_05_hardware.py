"""Hardware tests for L4-05 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L4_05_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


@pytest.mark.parametrize("w", hwp.MARKED)
def test_circuit_ideal(w):
    assert hwp.hw.ideal_probs(hwp.circuits()[w]) == pytest.approx({w: 1.0})


@needs_run
@pytest.mark.parametrize("w", hwp.MARKED)
def test_marked_item_found(w):
    r = hwp.analyse(RUN)[w]
    assert r["found"] == w
    assert r["P(marked)"] > 0.8
