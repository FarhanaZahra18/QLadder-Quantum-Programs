"""Hardware tests for L2-08 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L2_08_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


@pytest.mark.parametrize("n", hwp.SIZES)
def test_circuit_ideal(n):
    assert hwp.hw.ideal_probs(hwp.circuits()[f"ghz_{n}"]) == pytest.approx({"0" * n: 0.5, "1" * n: 0.5})


@needs_run
@pytest.mark.parametrize("n, minimum", [(3, 0.85), (5, 0.75)])
def test_mostly_all_equal(n, minimum):
    r = hwp.analyse(RUN)[f"GHZ-{n}"]
    assert r["P(all equal)"] > minimum
    assert abs(r["P(all 0)"] - r["P(all 1)"]) < 0.12


@needs_run
def test_more_qubits_more_noise():
    r = hwp.analyse(RUN)
    assert r["GHZ-5"]["P(all equal)"] < r["GHZ-3"]["P(all equal)"]
