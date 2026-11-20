"""Tests for the L7-12 fine hardware scan (offline: they read hardware_scan_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_12_hardware_scan", HERE / "hardware_scan.py")
scan = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scan)
RUN = scan.hw.load(HERE, "hardware_scan")
needs_run = pytest.mark.skipif(RUN is None, reason="no scan saved yet")


def test_fit_recovers_a_known_oscillation():
    t = np.array(scan.SCAN_TIMES, float)
    y = 0.5 + 0.4 * np.exp(-t / 150) * np.cos(2 * np.pi * 0.02 * t + 0.3)
    r = scan.fit_oscillation(t, y)
    assert r["frequency (kHz)"] == pytest.approx(20.0, abs=0.5)
    assert r["amplitude"] == pytest.approx(0.4, abs=0.03)


def test_scan_circuits_are_identity_without_noise():
    from qiskit.quantum_info import Statevector
    c = scan.circuits()
    assert len(c) == 2 * len(scan.SCAN_TIMES)
    for name in ("free_35", "dd_70"):
        assert Statevector(c[name].remove_final_measurements(inplace=False)).probabilities()[0] == pytest.approx(1.0)


@needs_run
def test_on_requested_qubits():
    assert {tuple(c["physical_qubits"]) for c in RUN["circuits"].values()} == {(0, 1)}


@needs_run
def test_fits_describe_the_data():
    r = scan.analyse(RUN)
    assert r["fit no DD"]["rms residual"] < 0.08
    assert r["fit with DD"]["rms residual"] < 0.08
