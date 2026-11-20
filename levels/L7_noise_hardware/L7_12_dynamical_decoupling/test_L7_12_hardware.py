"""Hardware tests for L7-12 (offline: they read hardware_counts.json, skipped until it exists)."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("L7_12_hardware", HERE / "hardware.py")
hwp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hwp)
RUN = hwp.hw.load(HERE)
needs_run = pytest.mark.skipif(RUN is None, reason="no hardware run saved yet")


def test_circuits_are_identity_without_noise():
    from qiskit.quantum_info import Statevector
    for name, qc in hwp.circuits().items():
        qc = qc.remove_final_measurements(inplace=False)
        assert Statevector(qc).probabilities()[0] == pytest.approx(1.0), name


@needs_run
def test_short_wait_is_good():
    r = hwp.analyse(RUN)
    assert r["fidelity without DD"][0] > 0.9
    assert r["fidelity with DD"][0] > 0.9


@needs_run
def test_idling_hurts():
    r = hwp.analyse(RUN)["fidelity without DD"]
    assert r[hwp.HW_TIMES[-1]] < r[0] - 0.05


@needs_run
def test_dd_pulses_reached_the_device():
    for t in hwp.HW_TIMES[1:]:
        free = RUN["circuits"][f"free_{t}"]["ops"].get("x", 0)
        dd = RUN["circuits"][f"dd_{t}"]["ops"].get("x", 0)
        assert dd >= free + 4                                    # 2 pulses x 2 qubits survived compilation


@needs_run
def test_fidelities_are_probabilities():
    r = hwp.analyse(RUN)
    for f in list(r["fidelity without DD"].values()) + list(r["fidelity with DD"].values()):
        assert 0.0 <= f <= 1.0
