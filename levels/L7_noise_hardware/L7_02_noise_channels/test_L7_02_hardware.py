"""Hardware tests for L7-02 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_02_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_ideal_state_matches_common():
    from qiskit.quantum_info import DensityMatrix
    qc = hwp.circuits()["i_z"].remove_final_measurements(inplace=False)
    assert np.allclose(DensityMatrix(qc).data, hwp.common.STATES["generic"])


@needs_run
def test_state_before_noise_close_to_ideal():
    r = hwp.analyse(RUN)["before"]
    assert np.linalg.norm(np.subtract(r["bloch"], r["ideal"])) < 0.15


@needs_run
@pytest.mark.parametrize("name", list(hwp.WEIGHTS))
def test_channel_shrinks_as_modelled(name):
    r = hwp.analyse(RUN)[name]
    assert np.allclose(r["bloch"], r["model"], atol=0.08)
