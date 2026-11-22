"""Tests for L8-09. Run from the repo root:  pytest"""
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


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_ry_correction_missing.py" for fw in FWS]
PS = (0.0, 0.005, 0.03, 0.1)


@lru_cache(maxsize=None)
def run(path, *args):
    return load(path).pec(*args)


# --- quasi-probabilities -------------------------------------------------------------------------------
@pytest.mark.parametrize("p", PS)
def test_quasi_probabilities_sum_to_one(p):
    c0, c1 = common.quasi(p)
    assert c0 + 3 * c1 == pytest.approx(1.0)


@pytest.mark.parametrize("p", PS[1:])
def test_inverse_weight_is_negative_and_gamma_above_one(p):
    assert common.quasi(p)[1] < 0 and common.gamma(p) > 1


@pytest.mark.parametrize("p", PS)
def test_inverse_undoes_depolarising_channel(p):
    """Pauli transfer: D_p scales X, Y, Z by f; the quasi-probability map scales them by c0 - c1 = 1/f."""
    c0, c1 = common.quasi(p)
    assert (c0 - c1) * (1 - 4 * p / 3) == pytest.approx(1.0)


def test_gamma_total_is_product_over_locations():
    assert len(common.locations()) == 12
    assert common.gamma_total() == pytest.approx(common.gamma(common.P1) ** 6 * common.gamma(common.P2) ** 6)


def test_sampling_is_reproducible_and_counts_add_up():
    a, b = common.sample(), common.sample()
    assert a == b and sum(a.values()) == common.SAMPLES


def test_sign_counts_non_identity_insertions():
    assert common.sign((0, 0)) == 1 and common.sign((1, 0)) == -1 and common.sign((2, 3)) == 1


def test_noise_free_needs_no_sampling():
    locs = common.locations(common.OPS, 0.0, 0.0)
    assert common.gamma_total(locs) == pytest.approx(1.0)
    assert set(common.sample(500, 1, locs)) == {(0,) * 12}


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
def test_noise_moves_value_away_from_ideal(impl):
    m = load(impl)
    assert abs(m.noisy() - m.ideal()) > 0.05


@pytest.mark.parametrize("impl", IMPLS)
def test_pec_within_three_standard_errors(impl):
    est, se = run(impl)
    assert abs(est - load(impl).ideal()) < 3 * se


@pytest.mark.parametrize("impl", IMPLS)
def test_pec_closer_than_noisy(impl):
    m = load(impl)
    assert abs(run(impl)[0] - m.ideal()) < 0.2 * abs(m.noisy() - m.ideal())


@pytest.mark.parametrize("impl", IMPLS)
def test_one_qubit_noise_only_is_also_cancelled(impl):
    m = load(impl)
    est, se = run(impl, common.SAMPLES, common.SEED, common.P1, 0.0)
    assert abs(est - m.ideal()) < 3 * se


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("k", (0, 2))                               # k = 0: after an RY; k = 2: after a CNOT
def test_inserted_pauli_changes_the_result(impl, k):
    pattern = tuple(1 if j == k else 0 for j in range(12))       # X at location k
    m = load(impl)
    assert abs(m.noisy(pattern) - m.noisy()) > 1e-3


@pytest.mark.parametrize("impl", IMPLS)
def test_error_bar_shrinks_with_samples(impl):
    se_small = run(impl, 2000, 1)[1]
    assert se_small > 2.5 * run(impl)[1]                          # about sqrt(10) = 3.2


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
def test_frameworks_agree(fw):
    q = load("qiskit_impl.py")
    m = load(f"{fw}_impl.py")
    assert m.ideal() == pytest.approx(q.ideal()) and m.noisy() == pytest.approx(q.noisy())
    assert run(f"{fw}_impl.py")[0] == pytest.approx(run("qiskit_impl.py")[0], abs=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_with_few_samples(bug):
    est, se = run(bug, 2000, 1)
    assert abs(est - load(bug).ideal()) < 3 * se


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_closer_than_noisy(bug):
    m = load(bug)
    assert abs(run(bug)[0] - m.ideal()) < abs(m.noisy() - m.ideal())


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_noise_free_run(bug):
    m = load(bug)
    est, _ = run(bug, 500, 1, 0.0, 0.0)
    assert est == pytest.approx(m.ideal())


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_with_one_qubit_noise_only(bug):
    m = load(bug)
    est, se = run(bug, common.SAMPLES, common.SEED, common.P1, 0.0)
    assert abs(est - m.ideal()) > 5 * se


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_single_insertion(bug):
    pattern = (1,) + (0,) * 11                                    # X after the first RY
    m = load(bug)
    assert m.noisy(pattern) == pytest.approx(m.noisy())
