"""Hardware tests for L8-07 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L8_07_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_folded_circuits_are_ideally_the_same():
    c = hwp.circuits()
    ref = hwp.hw.ideal_probs(c["fold_s1_r0"])
    for name in ("fold_s5_r0", "cxfold_s3_r1"):
        assert hwp.hw.tvd(hwp.hw.ideal_probs(c[name]), ref) < 1e-9
    assert hwp.ideal() == pytest.approx(-0.9039, abs=1e-3)


@needs_run
def test_folds_survived_compilation():
    cz = [RUN["circuits"][f"fold_s{s}_r0"]["ops"].get("cz", 0) for s in hwp.common.SCALES]
    assert cz == [hwp.HW_LAYERS * s for s in hwp.common.SCALES]


@needs_run
def test_more_folding_more_noise():
    v = hwp.analyse(RUN)["fold"]["values"]
    assert abs(v[1]) > abs(v[3]) > abs(v[5])


@needs_run
def test_zne_moves_towards_the_ideal():
    r = hwp.analyse(RUN)
    raw = abs(r["fold"]["values"][1] - r["ideal"])
    assert min(abs(r["fold"]["linear"] - r["ideal"]), abs(r["fold"]["richardson"] - r["ideal"])) < raw
