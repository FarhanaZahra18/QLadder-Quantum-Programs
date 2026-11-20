"""Hardware tests for L7-01 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_01_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_tomography_circuits_ideal():
    from qiskit.quantum_info import Statevector
    qc = hwp.circuits()["pure2_y"].remove_final_measurements(inplace=False)
    p0 = Statevector(qc).probabilities([0])[0]
    assert 2 * p0 - 1 == pytest.approx(hwp.common.bloch(hwp.common.classical_pure(*hwp.common.PURE_CASES[2]))[1])


@needs_run
@pytest.mark.parametrize("i", range(len(hwp.common.PURE_CASES)))
def test_pure_states_nearly_pure(i):
    r = hwp.analyse(RUN)[f"pure{i}"]
    assert r["purity"] > 0.9
    assert np.linalg.norm(np.subtract(r["bloch"], r["ideal"])) < 0.15


@needs_run
def test_entangled_half_is_mixed():
    r = hwp.analyse(RUN)
    assert r["reduced2"]["purity"] < 0.6                     # theta = pi/2: maximally entangled, ideal 0.5
    assert r["reduced0"]["purity"] > 0.9                     # theta = 0: not entangled, stays pure


@needs_run
def test_classical_mixture_is_mixed():
    r = hwp.analyse(RUN)["mixture |0>,|1>"]
    assert r["purity"] < 0.6
    assert r["entropy"] > 0.9


@needs_run
def test_physical_bloch_vectors():
    for k, v in hwp.analyse(RUN).items():
        assert np.linalg.norm(v["bloch"]) < 1.05, k           # |r| <= 1, plus shot noise
