"""Hardware tests for L1-13 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L1_13_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuit_is_uniform_ideally():
    p = hwp.hw.ideal_probs(hwp.circuits()["random_bits"])
    assert len(p) == 8 and all(v == pytest.approx(1 / 8) for v in p.values())


@needs_run
def test_every_outcome_close_to_one_eighth():
    assert hwp.analyse(RUN)["max outcome deviation from 1/8"] < 0.03


@needs_run
def test_each_bit_close_to_fair():
    for p1 in hwp.analyse(RUN)["P(1) per qubit"].values():
        assert 0.44 < p1 < 0.56


@needs_run
def test_dice_faces_close_to_one_sixth():
    for p in hwp.analyse(RUN)["dice"].values():
        assert abs(p - 1 / 6) < 0.03


@needs_run
def test_not_a_seeded_simulator():
    # control: 4096 shots of a fair source are never exactly 512 per outcome
    assert len(set(hwp.hw.counts(RUN, "random_bits").values())) > 1
