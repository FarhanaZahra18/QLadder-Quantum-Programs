"""Hardware tests for L7-06 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_06_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


@needs_run
def test_compiled_to_native_ibm_gates():
    assert set(hwp.analyse(RUN)["compiled gates"]) <= hwp.NATIVE_IBM


@needs_run
def test_hardware_output_close_to_ideal():
    assert hwp.analyse(RUN)["TVD from ideal"] < 0.15
