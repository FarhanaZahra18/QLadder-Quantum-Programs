"""Hardware tests for L7-09 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_09_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_fragment_circuits_reproduce_ideal_cut():
    up = {"I": None}
    p = {n: hwp.hw.ideal_probs(qc) for n, qc in hwp.circuits().items()}
    to_counts = lambda d: {k: v * 10 ** 6 for k, v in d.items()}
    up = {"I": hwp.hw.expect_z(to_counts(p["up_z"]), [0])}
    for b in ("x", "y", "z"):
        up[b.upper()] = hwp.hw.expect_z(to_counts(p[f"up_{b}"]), [0, 1])
    down = {s: hwp.hw.expect_z(to_counts(p[f"down_{s}"]), [2]) for s in hwp.common.PREPS}
    assert hwp.impl.recombine(up, down) == pytest.approx(hwp.common.by_hand(), abs=1e-9)


@needs_run
def test_cut_result_close_to_ideal():
    r = hwp.analyse(RUN)
    assert abs(r["cut result"] - r["ideal"]) < 0.15


@needs_run
def test_uncut_result_close_to_ideal():
    r = hwp.analyse(RUN)
    assert abs(r["uncut result"] - r["ideal"]) < 0.12
