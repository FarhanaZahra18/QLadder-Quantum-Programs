"""Hardware tests for L4-03 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L4_03_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


@pytest.mark.parametrize("s", hwp.SECRETS)
def test_circuit_ideal(s):
    from qiskit_aer.primitives import SamplerV2
    c = SamplerV2(seed=1).run([hwp.circuits()[s]], shots=50).result()[0].data.c.get_counts()
    assert {k[::-1] for k in c} == {s}


@needs_run
@pytest.mark.parametrize("s", hwp.SECRETS)
def test_secret_recovered(s):
    r = hwp.analyse(RUN)[s]
    assert r["recovered"] == s
    assert r["P(secret)"] > 0.7
