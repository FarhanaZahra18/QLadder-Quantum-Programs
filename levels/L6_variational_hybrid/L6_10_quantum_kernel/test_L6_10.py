"""Tests for L6-10. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_kernel_not_symmetric.py" for fw in ("qiskit", "pennylane", "cirq")]


@lru_cache(maxsize=None)
def result(path: str):
    return load(path).run()


def test_data_and_reference():
    assert (np.r_[common.TRAIN_Y, common.TEST_Y] > 0).sum() == 20                # balanced over all 40
    a, b = common.TRAIN_X[0], common.TRAIN_X[5]
    assert common.classical_kernel(a, a) == pytest.approx(1.0)
    assert common.classical_kernel(a, b) == pytest.approx(common.classical_kernel(b, a))


@pytest.mark.parametrize("impl", IMPLS)
def test_kernel_entries_match_reference(impl):
    mod = load(impl)
    for a, b in [(common.TRAIN_X[0], common.TRAIN_X[1]), (common.TEST_X[3], common.TRAIN_X[7]), (common.TEST_X[9], common.TEST_X[9])]:
        assert mod.kernel(a, b) == pytest.approx(common.classical_kernel(a, b), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_training_kernel_is_a_valid_kernel(impl):
    K = result(impl)[0]
    assert np.allclose(K, K.T, atol=1e-12)
    assert np.allclose(np.diag(K), 1.0)
    assert np.linalg.eigvalsh(K)[0] > -1e-9                                       # positive semi-definite


@pytest.mark.parametrize("impl", IMPLS)
def test_classifier_accuracy(impl):
    _, _, acc_tr, acc_te = result(impl)
    assert acc_tr == 1.0 and acc_te == pytest.approx(0.95)


def test_frameworks_agree():
    Ks = [result(i)[0] for i in IMPLS]
    assert np.allclose(Ks[0], Ks[1], atol=1e-10) and np.allclose(Ks[0], Ks[2], atol=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_simple_kernel_checks(bug):
    K, K_test, acc_tr, _ = result(bug)
    assert np.allclose(np.diag(K), 1.0)
    assert K.min() >= 0 and K.max() <= 1 + 1e-12
    assert np.all(np.real(np.linalg.eigvals(K)) > 0)                             # triangular: eigenvalues = 1
    assert acc_tr == 1.0
    assert np.allclose(K_test, load("qiskit_impl.py").cross_kernel(common.TEST_X, common.TRAIN_X), atol=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    K, _, _, acc_te = result(bug)
    assert not np.allclose(K, K.T)
    assert acc_te == pytest.approx(0.80)                                          # correct code: 0.95
