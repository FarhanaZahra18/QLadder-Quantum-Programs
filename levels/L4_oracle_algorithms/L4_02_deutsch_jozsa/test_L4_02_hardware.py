"""Hardware tests for L4-02 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L4_02_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuits_ideal():
    for name, qc in hwp.circuits().items():
        p0 = hwp.hw.ideal_probs(qc).get("0000", 0) + hwp.hw.ideal_probs(qc).get("0001", 0)   # inputs 000, any answer bit
        assert p0 == pytest.approx(1.0 if hwp.common.kind(name) == "constant" else 0.0, abs=1e-9)


@needs_run
@pytest.mark.parametrize("name", hwp.common.FUNCTIONS)
def test_every_function_classified_correctly(name):
    r = hwp.analyse(RUN)[name]
    assert r["answer"] == r["truth"]


@needs_run
@pytest.mark.parametrize("name", hwp.common.FUNCTIONS)
def test_clear_margin(name):
    p0 = hwp.analyse(RUN)[name]["P(000)"]
    assert p0 > 0.8 if hwp.common.kind(name) == "constant" else p0 < 0.15
