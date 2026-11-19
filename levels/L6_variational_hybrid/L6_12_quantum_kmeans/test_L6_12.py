"""Tests for L6-12. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_swap_test_misread.py" for fw in ("qiskit", "pennylane", "cirq")]
PAIRS = [(0.3, 0.3), (0.4, 2.0), (0.0, np.pi), (1.1, 2.6), (2.9, 0.2)]


@lru_cache(maxsize=None)
def clustering(path: str):
    labels, cents, iters, _ = load(path).run()
    return tuple(labels), tuple(cents), iters


def test_classical_kmeans_finds_the_clusters():
    labels, cents, _, _ = common.kmeans(common.classical_distance)
    assert np.array_equal(labels, common.TRUE_LABELS)
    assert np.allclose(cents, common.CENTRES, atol=0.15)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", PAIRS)
def test_swap_test_probability_and_distance(impl, pair):
    mod = load(impl)
    a, b = pair
    assert mod.p0(a, b) == pytest.approx((1 + common.classical_overlap2(a, b)) / 2, abs=1e-10)
    assert mod.distance(a, b) == pytest.approx(common.classical_distance(a, b), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_quantum_kmeans_matches_classical(impl):
    labels, cents, iters = clustering(impl)
    ref_labels, ref_cents, ref_iters, _ = common.kmeans(common.classical_distance)
    assert labels == tuple(ref_labels) and iters == ref_iters
    assert np.allclose(cents, ref_cents, atol=1e-10)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_clustering_is_identical(bug):
    labels, cents, iters = clustering(bug)
    assert np.array_equal(labels, common.TRUE_LABELS)
    assert np.allclose(cents, clustering("qiskit_impl.py")[1], atol=1e-10)
    assert load(bug).distance(1.2, 1.2) == pytest.approx(0.0, abs=1e-10)          # same state: distance 0


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_distance_values(bug):
    mod = load(bug)
    assert mod.distance(0.0, np.pi) == pytest.approx(0.5, abs=1e-10)               # orthogonal states: should be 1
    a, b = PAIRS[1]
    assert mod.distance(a, b) == pytest.approx(common.classical_distance(a, b) / 2, abs=1e-10)
