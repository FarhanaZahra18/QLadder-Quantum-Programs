"""Tests for L6-14. Run from the repo root:  pytest  (q0-first states)"""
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
BUGS = [f"buggy/{fw}_buggy_trash_not_reset.py" for fw in ("qiskit", "pennylane", "cirq")]
ALL_A = list(common.TRAIN_A) + list(common.TEST_A)


@lru_cache(maxsize=None)
def trained(path: str):
    t, hist = load(path).run()
    return tuple(t), tuple(hist)


def test_reduced_fidelity_helper():
    s = np.zeros(8)
    s[0b000], s[0b101] = 1 / np.sqrt(2), 1 / np.sqrt(2)                  # (|0>|0>|0> + |1>|0>|1>)/sqrt 2
    assert common.reduced_fidelity(s, common.psi(np.pi / 4), keep=(0, 2)) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_perfect_encoder_by_hand(impl):
    """With all angles 0 the encoder is just CNOT, which maps cos|00> + sin|11> to (cos|0> + sin|1>)|0>."""
    mod = load(impl)
    for a in ALL_A:
        assert mod.trash_p0(np.zeros(4), a) == pytest.approx(1.0)
        assert mod.reconstruction_fidelity(np.zeros(4), a) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_training_compresses_and_generalises(impl):
    t, hist = trained(impl)
    mod = load(impl)
    assert hist[-1] < 1e-8 < hist[0]
    for a in ALL_A:                                                       # train and unseen test states
        assert mod.reconstruction_fidelity(np.array(t), a) == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("impl", IMPLS)
def test_untrained_encoder_loses_information(impl):
    mod = load(impl)
    for a in common.TRAIN_A:
        assert mod.reconstruction_fidelity(common.T0, a) < 0.97


def test_frameworks_agree():
    hs = [np.array(trained(i)[1]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_trains_and_reconstructs(bug):
    t, hist = trained(bug)
    assert hist[-1] < 1e-8                                                # training is unaffected
    for a in ALL_A:
        assert load(bug).reconstruction_fidelity(np.array(t), a) == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_untrained_control(bug):
    mod = load(bug)
    for a in common.TRAIN_A:
        assert mod.reconstruction_fidelity(common.T0, a) == pytest.approx(1.0, abs=1e-9)    # "perfect" with no training
