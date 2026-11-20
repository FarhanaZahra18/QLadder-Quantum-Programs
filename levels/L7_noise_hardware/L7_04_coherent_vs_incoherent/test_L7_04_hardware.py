"""Hardware tests for L7-04 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_04_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_coherent_chain_ideal():
    from qiskit.quantum_info import Statevector
    qc = hwp.circuits()["coh_4"].remove_final_measurements(inplace=False)
    assert 1 - Statevector(qc).probabilities()[0] == pytest.approx(hwp.common.classical_coherent(4))


@needs_run
def test_classification_on_hardware():
    r = hwp.analyse(RUN)
    assert r["coherent classified as"] == "coherent"
    assert r["incoherent classified as"] == "incoherent"


@needs_run
def test_coherent_excess_matches_model():
    r = hwp.analyse(RUN)["coherent excess"]
    for n in (4, 8):
        assert r[n] == pytest.approx(hwp.common.classical_coherent(n), abs=0.08)


@needs_run
def test_device_baseline_is_small():
    assert max(hwp.analyse(RUN)["device baseline"].values()) < 0.1
