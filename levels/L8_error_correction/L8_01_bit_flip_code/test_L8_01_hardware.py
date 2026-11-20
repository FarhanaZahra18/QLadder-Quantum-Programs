"""Hardware tests for L8-01 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L8_01_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")
SINGLE = [c for c in hwp.CASES if c[2] and not isinstance(c[0], tuple)]


def test_dynamic_circuits_use_feed_forward():
    c = hwp.circuits()
    assert "if_else" in c[hwp.name(0, 0.0, True)].count_ops()
    assert "if_else" not in c[hwp.name(0, 0.0, False)].count_ops()


@needs_run
@pytest.mark.parametrize("case", SINGLE, ids=[hwp.name(*c) for c in SINGLE])
def test_syndrome_points_to_the_error(case):
    assert hwp.analyse(RUN)[hwp.name(*case)]["syndrome"] == hwp.common.EXPECTED_SYNDROME[case[0]]


@needs_run
@pytest.mark.parametrize("case", SINGLE, ids=[hwp.name(*c) for c in SINGLE])
def test_single_errors_are_corrected(case):
    # about 20 CZs after routing, plus idle time during the mid-circuit decision: real values 0.82-0.96
    assert hwp.analyse(RUN)[hwp.name(*case)]["P(recovered)"] > 0.75


@needs_run
def test_correction_beats_no_correction():
    r = hwp.analyse(RUN)
    assert r[hwp.name(0, 0.0, True)]["P(recovered)"] > r[hwp.name(0, 0.0, False)]["P(recovered)"] + 0.5


@needs_run
def test_controls_fail_as_expected():
    r = hwp.analyse(RUN)
    assert r[hwp.name(0, 0.0, False)]["P(recovered)"] < 0.2              # error on q0, no correction
    assert r[hwp.name((0, 1), 0.0, True)]["P(recovered)"] < 0.2          # two flips: the code fails
    assert r[hwp.name(1, 0.0, False)]["P(recovered)"] > 0.85             # q1 alone does not reach q0
