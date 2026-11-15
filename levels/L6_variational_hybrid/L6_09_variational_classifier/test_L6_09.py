"""Tests for L6-09. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_labels_mismatched.py" for fw in ("qiskit", "pennylane", "cirq")]


@lru_cache(maxsize=None)
def trained(path: str):
    w, b, hist, acc_tr, acc_te = load(path).run()
    return tuple(w), b, tuple(hist), acc_tr, acc_te


def test_data_is_balanced_and_learnable():
    assert (common.TRAIN_Y > 0).sum() == 10 and (common.TEST_Y > 0).sum() == 10
    teacher = np.array([common.model_z0(x, common.TEACHER_W) for x in common.TRAIN_X])
    assert np.mean(np.sign(teacher - np.median(teacher)) == common.TRAIN_Y) > 0.8   # the teacher explains the labels


@pytest.mark.parametrize("impl", IMPLS)
def test_batched_prediction_matches_reference(impl):
    w = np.array([0.3, -0.8, 1.1, 0.5])
    ref = [common.model_z0(x, w) for x in common.TEST_X]
    assert np.allclose(load(impl).predict(w, common.TEST_X), ref, atol=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_training_learns_the_task(impl):
    _, _, hist, acc_tr, acc_te = trained(impl)
    assert hist[-1] < hist[0]
    assert acc_tr >= 0.85 and acc_te >= 0.85


def test_frameworks_follow_the_same_path():
    hs = [np.array(trained(i)[2]) for i in IMPLS]
    assert np.allclose(hs[0], hs[1], atol=1e-9) and np.allclose(hs[0], hs[2], atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_training_looks_ok(bug):
    _, _, hist, acc_tr, _ = trained(bug)
    assert hist[-1] < hist[0]                     # loss falls
    assert acc_tr > 0.5                           # beats chance on its own training pairs


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_on_held_out_test_set(bug):
    _, _, _, _, acc_te = trained(bug)
    assert acc_te < 0.6                           # correct code: 0.85
    x, y = load(bug).training_set()
    assert not np.array_equal(y, common.TRAIN_Y)  # a direct check of the data pipeline
