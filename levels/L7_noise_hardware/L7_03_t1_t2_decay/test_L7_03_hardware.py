"""Hardware tests for L7-03 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_03_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_echo_circuit_returns_to_zero_without_noise():
    from qiskit.quantum_info import Statevector
    qc = hwp.circuits()["echo_100"].remove_final_measurements(inplace=False)
    assert Statevector(qc).probabilities()[0] == pytest.approx(1.0)


@needs_run
def test_all_on_one_qubit():
    assert hwp.analyse(RUN)["same qubit for all"]


@needs_run
def test_decay_is_visible():
    p1 = list(hwp.analyse(RUN)["P(1) after wait"].values())
    assert p1[0] > 0.9
    assert p1[-1] < 0.75 * p1[0]


@needs_run
def test_fits_agree_with_ibm_calibration():
    r = hwp.analyse(RUN)
    assert 0.5 < r["fitted T1 (us)"] / r["IBM reported T1 (us)"] < 2.0
    assert 0.3 < r["fitted T2 echo (us)"] / r["IBM reported T2 (us)"] < 3.0


@needs_run
def test_t2_within_physical_limit():
    r = hwp.analyse(RUN)
    assert r["fitted T2 echo (us)"] < 2.2 * r["fitted T1 (us)"]        # T2 <= 2 T1, plus fit error
