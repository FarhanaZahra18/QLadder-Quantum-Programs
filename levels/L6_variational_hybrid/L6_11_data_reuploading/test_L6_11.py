"""Tests for L6-11. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_data_loaded_once.py" for fw in ("qiskit", "pennylane", "cirq")]
XS = np.array([0.2, 1.3, 2.9, 4.4, 6.0])


@lru_cache(maxsize=None)
def trained(path: str, task: str):
    w, hist, acc_tr, acc_te = load(path).run(task)
    return tuple(w), tuple(hist), acc_tr, acc_te


def test_tasks_are_balanced():
    for task in common.TASKS:
        _, ytr, _, yte = common.TASKS[task]
        assert abs(ytr.sum()) <= 2 and abs(yte.sum()) <= 4


def test_frequency_limit_of_one_upload():
    """One upload: f(x) = a + b cos x + c sin x, so fitting it with those 3 terms is exact."""
    w = np.random.default_rng(0).uniform(-2, 2, 9)
    x = np.linspace(0, 2 * np.pi, 30)
    f1 = np.array([common.model_z(v, w, uploads=[0]) for v in x])
    basis = np.column_stack([np.ones_like(x), np.cos(x), np.sin(x)])
    assert np.allclose(basis @ np.linalg.lstsq(basis, f1, rcond=None)[0], f1, atol=1e-10)
    f3 = np.array([common.model_z(v, w) for v in x])
    assert not np.allclose(basis @ np.linalg.lstsq(basis, f3, rcond=None)[0], f3, atol=1e-3)


@pytest.mark.parametrize("impl", IMPLS)
def test_predictions_match_reference(impl):
    w = np.random.default_rng(3).uniform(-2, 2, 9)
    assert np.allclose(load(impl).predict(w, XS), [common.model_z(x, w) for x in XS], atol=1e-10)


def test_cirq_shortcut_matches_cirq_simulator():
    mod = load("cirq_impl.py")
    w = np.random.default_rng(4).uniform(-2, 2, 9)
    assert np.allclose([mod.simulate(w, x) for x in XS], mod.predict(w, XS), atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_reuploading_learns_sin3x(impl):
    _, hist, acc_tr, acc_te = trained(impl, "sin3x")
    assert hist[-1] < hist[0]
    assert acc_tr == 1.0 and acc_te == 1.0


def test_frameworks_follow_the_same_path():
    hs = [np.array(trained(i, "sin3x")[1]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_looks_fine_on_an_easy_task(bug):
    _, hist, acc_tr, acc_te = trained(bug, "cosx")
    assert hist[-1] < hist[0] and acc_tr >= 0.95 and acc_te >= 0.95
    assert trained(bug, "sin3x")[1][-1] < trained(bug, "sin3x")[1][0]          # loss still falls on the hard task


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_on_sin3x(bug):
    _, _, acc_tr, acc_te = trained(bug, "sin3x")
    assert acc_tr <= 0.6 and acc_te <= 0.5                                       # correct code: 1.00 / 1.00
