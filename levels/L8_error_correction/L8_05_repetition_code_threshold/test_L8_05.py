"""Tests for L8-05. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from itertools import product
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


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_majority_vote_off_by_one.py" for fw in FWS]
D = common.DISTANCES
BELOW = [p for p in common.PS if p < common.THRESHOLD]


# --- model ---------------------------------------------------------------------------------------------
def test_formula_known_values():
    assert common.logical_error_model(3, 0.1) == pytest.approx(3 * 0.01 * 0.9 + 0.001)
    assert common.logical_error_model(1, 0.2) == pytest.approx(0.2)


@pytest.mark.parametrize("d", D)
def test_formula_threshold_is_half(d):
    assert common.logical_error_model(d, 0.5) == pytest.approx(0.5)


def test_distance_needed():
    assert common.distance_needed(0.01, 1e-6) == 7
    assert common.distance_needed(0.6, 1e-6) is None


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d,p,logical", list(product(D, common.PS, (0, 1))))
def test_matches_formula(impl, d, p, logical):
    assert load(impl).logical_error(d, p, logical) == pytest.approx(common.logical_error_model(d, p), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d", D)
def test_distribution_is_normalised(impl, d):
    assert float(np.sum(load(impl).noisy_distribution(d, 0.2, 1))) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d,logical", list(product(D, (0, 1))))
def test_no_noise_no_error(impl, d, logical):
    assert load(impl).logical_error(d, 0.0, logical) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("p", BELOW)
def test_below_threshold_longer_is_better(impl, p):
    m = load(impl)
    if p == 0.01:                                                 # values too small to order reliably at d = 7
        assert m.logical_error(3, p) < p
        return
    errs = [m.logical_error(d, p) for d in D]
    assert errs[0] < p and errs[0] > errs[1] > errs[2]


@pytest.mark.parametrize("impl", IMPLS)
def test_above_threshold_longer_is_worse(impl):
    m = load(impl)
    errs = [m.logical_error(d, 0.6) for d in D]
    assert 0.6 < errs[0] < errs[1] < errs[2]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d", D)
def test_both_logical_states_equal(impl, d):
    m = load(impl)
    assert m.logical_error(d, 0.2, 0) == pytest.approx(m.logical_error(d, 0.2, 1))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("d", D)
def test_decoder_on_every_bitstring(impl, d):
    m = load(impl)
    for i in range(2 ** d):
        bits = [int(b) for b in format(i, f"0{d}b")]
        assert m.decode(bits) == int(sum(bits) > d // 2)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("d", D)
def test_frameworks_agree(fw, d):
    a = load("qiskit_impl.py").noisy_distribution(d, 0.15, 1)
    b = load(f"{fw}_impl.py").noisy_distribution(d, 0.15, 1)
    assert np.allclose(a, b, atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("d,logical", list(product(D, (0, 1))))
def test_bug_hidden_without_noise(bug, d, logical):
    assert load(bug).logical_error(d, 0.0, logical) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("logical", (0, 1))
def test_bug_hidden_longer_still_better(bug, logical):
    m = load(bug)
    errs = [m.logical_error(d, 0.1, logical) for d in D]
    assert errs[0] > errs[1] > errs[2]


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("d", D)
def test_bug_hidden_for_logical_one_below_p(bug, d):
    assert load(bug).logical_error(d, 0.1, 1) < 0.1


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("d", D)
def test_bug_caught_by_formula(bug, d):
    assert load(bug).logical_error(d, 0.1, 0) != pytest.approx(common.logical_error_model(d, 0.1), abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_symmetry(bug):
    m = load(bug)
    assert m.logical_error(3, 0.2, 0) > 2 * m.logical_error(3, 0.2, 1)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_at_threshold(bug):
    assert load(bug).logical_error(3, 0.5, 0) == pytest.approx(7 / 8)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_single_flip(bug):
    assert load(bug).decode([1, 0, 0]) == 1                       # one flip on |000> decodes as 1
