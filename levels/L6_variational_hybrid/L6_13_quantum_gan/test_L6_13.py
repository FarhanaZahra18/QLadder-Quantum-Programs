"""Tests for L6-13. Run from the repo root:  pytest  (outcomes q0 first)"""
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
BUGS = [f"buggy/{fw}_buggy_generator_never_updated.py" for fw in ("qiskit", "pennylane", "cirq")]
PHI = np.array([0.4, 1.3, 2.2, 2.9])
T = np.array([0.7, -0.4, 1.9, 0.3])


@lru_cache(maxsize=None)
def trained(path: str):
    t, phi, hist = load(path).run()
    return tuple(t), tuple(phi), tuple(hist)


@pytest.mark.parametrize("impl", IMPLS)
def test_discriminator_values(impl):
    assert np.allclose(load(impl).d_values(PHI), np.sin(PHI / 2) ** 2, atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_generator_qubit_order(impl):
    p = load(impl).gen_probs(np.array([np.pi, 0.0, 0.0, 0.0]))       # RY(pi) on q0, then CNOT: |11>
    assert np.allclose(p, [0, 0, 0, 1], atol=1e-10)
    p = load(impl).gen_probs(np.array([0.0, np.pi, 0.0, 0.0]))       # RY(pi) on q1: |01>
    assert np.allclose(p, [0, 1, 0, 0], atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_fake_score_is_expected_discriminator_value(impl):
    mod = load(impl)
    assert mod.fake_score(T, PHI) == pytest.approx(np.dot(mod.gen_probs(T), mod.d_values(PHI)), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_gan_reaches_equilibrium(impl):
    t, phi, hist = trained(impl)
    mod = load(impl)
    assert hist[-1][0] < 1e-4                                         # KL(real || generated)
    assert np.allclose(mod.gen_probs(np.array(t)), common.P_REAL, atol=1e-3)
    assert np.allclose(mod.d_values(np.array(phi)), 0.5, atol=1e-3)


def test_frameworks_follow_the_same_path():
    hs = [np.array(trained(i)[2]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_training_seems_to_work(bug):
    _, _, hist = trained(bug)
    assert hist[-1][1] > hist[0][1]                                   # discriminator separates real from fake better


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    t, _, hist = trained(bug)
    assert np.allclose(t, common.T0)                                  # generator angles never moved
    assert hist[-1][0] == pytest.approx(hist[0][0])                   # KL never improves
    assert hist[-1][0] > 1.0
