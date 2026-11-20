"""Hardware tests for L7-11 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_11_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_hardware_sequences_return_to_zero_ideally():
    from qiskit.quantum_info import Statevector
    for name in ("m1_s0", "m100_s3"):
        qc = hwp.circuits()[name].remove_final_measurements(inplace=False)
        assert Statevector(qc).probabilities()[0] == pytest.approx(1.0)


@needs_run
def test_survival_decays():
    curve = hwp.analyse(RUN)["P(0) by length"]
    assert curve[1] > 0.95
    assert curve[1500] < curve[1] - 0.02


@needs_run
def test_error_per_clifford_is_small_but_not_zero():
    assert 1e-5 < hwp.analyse(RUN)["error per Clifford"] < 1e-2


@needs_run
def test_agrees_with_ibm_calibration():
    r = hwp.analyse(RUN)
    assert 0.2 < r["error per sx gate (ours)"] / r["IBM reported sx error"] < 5


@needs_run
def test_all_on_one_qubit():
    assert len({tuple(c["physical_qubits"]) for c in RUN["circuits"].values()}) == 1
