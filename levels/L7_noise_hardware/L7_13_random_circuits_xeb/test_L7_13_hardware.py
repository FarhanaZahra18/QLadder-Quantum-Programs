"""Hardware tests for L7-13 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_13_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_hardware_circuits_match_simulation():
    import numpy as np
    qc = hwp.circuits()["d4_s1"]
    assert np.allclose(np.array([hwp.hw.ideal_probs(qc).get(format(k, "04b"), 0) for k in range(16)]),
                       hwp.impl.ideal_probs(4, 1))


@needs_run
def test_shallow_circuits_score_high():
    assert hwp.analyse(RUN)["XEB by depth"][1] > 0.7


@needs_run
def test_fidelity_falls_with_depth():
    r = hwp.analyse(RUN)
    assert r["XEB by depth"][12] < r["XEB by depth"][1]
    assert 0.8 < r["fidelity per cycle"] < 1.0


@needs_run
def test_wrong_bit_order_is_visible_on_hardware():
    r = hwp.analyse(RUN)
    for d in (4, 8, 12):
        assert r["XEB with bit order reversed (wrong)"][d] < r["XEB by depth"][d] - 0.2
