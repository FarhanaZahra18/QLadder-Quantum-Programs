"""Tests for L7-05. Run from the repo root:  pytest  (q0-first bitstrings)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_flip_probs_swapped.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_readout_channel_is_valid(impl):
    k = load(impl).readout_kraus()
    assert np.allclose(sum(x.conj().T @ x for x in k), np.eye(2))


@pytest.mark.parametrize("impl", IMPLS)
def test_calibration_matches_confusion_model(impl):
    assert np.allclose(load(impl).calibration_matrix(), common.confusion(), atol=1e-10)
    assert load(impl).measured_probs("01")[0] == pytest.approx(common.P10 * (1 - common.P01))   # q1 read as 0


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", list(common.IDEAL))
def test_noisy_and_mitigated_probabilities(impl, name):
    mod = load(impl)
    assert np.allclose(mod.ideal_probs(name), common.IDEAL[name], atol=1e-10)
    assert np.allclose(mod.measured_probs(name), common.confusion() @ common.IDEAL[name], atol=1e-10)
    assert np.allclose(mod.mitigated_probs(name), common.IDEAL[name], atol=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_mitigation_still_perfect(bug):
    mod = load(bug)
    for name in common.IDEAL:
        assert np.allclose(mod.mitigated_probs(name), common.IDEAL[name], atol=1e-10)
    k = mod.readout_kraus()
    assert np.allclose(sum(x.conj().T @ x for x in k), np.eye(2))
    assert np.allclose(mod.calibration_matrix(0.05, 0.05), common.confusion(0.05, 0.05), atol=1e-10)   # symmetric


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_calibration_vs_spec(bug):
    mod = load(bug)
    assert not np.allclose(mod.calibration_matrix(), common.confusion(), atol=1e-3)
    assert mod.measured_probs("00")[1] == pytest.approx(common.P10 * (1 - common.P10))            # 0 -> 1 with 8 %
