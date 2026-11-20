"""Tests for L7-11. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@lru_cache(maxsize=None)
def curve(relpath: str):
    return load(relpath).rb_curve()


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_inverse_order_reversed.py" for fw in FWS]


def test_clifford_group():
    mats = [common.word_matrix(w) for w in common.CLIFFORDS]
    assert len(mats) == 24
    for a in mats[:6]:
        for b in mats:
            common.index_of(a @ b)                     # closed under multiplication (raises if not)
    with pytest.raises(ValueError):
        common.index_of(np.diag([1, np.exp(0.3j)]))    # control: a T-like gate is not a Clifford


def test_fit_recovers_known_decay():
    A, p, B = common.fit_decay(common.LENGTHS, [0.4 * 0.97 ** m + 0.55 for m in common.LENGTHS])
    assert (A, p, B) == pytest.approx((0.4, 0.97, 0.55), abs=2e-3)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("m", [1, 2, 5, 25])
def test_noise_free_sequences_return_to_zero(impl, m):
    for s in common.SEEDS:
        assert load(impl).survival(common.random_sequence(m, s), 0.0) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_curve_matches_model(impl):
    for m, p in curve(impl).items():
        assert p == pytest.approx(common.survival_model(m), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_fitted_error_per_clifford(impl):
    c = curve(impl)
    A, p, B = common.fit_decay(list(c), list(c.values()))
    assert common.error_per_clifford(p) == pytest.approx(common.LAM / 2, abs=5e-4)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_length_one(bug):
    for s in common.SEEDS:
        assert load(bug).survival(common.random_sequence(1, s), 0.0) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_longer_noise_free_sequences(bug):
    p = [load(bug).survival(common.random_sequence(5, s), 0.0) for s in common.SEEDS]
    assert min(p) < 0.99
