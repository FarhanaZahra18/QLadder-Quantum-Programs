"""Tests for L4-08. Run from the repo root:  pytest  (cycle of 16 sites, start at 8)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_coin_only_first_step.py" for fw in ("qiskit", "pennylane", "cirq")]


def test_classical_spread_is_sqrt_t():
    for t in range(8):
        assert abs(common.spread(common.classical_probs(t)) - np.sqrt(t)) < 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("t", range(9))
def test_matches_numpy_coined_walk(impl, t):
    assert np.allclose(load(impl).position_probs(t), common.quantum_probs(t), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_symmetric_and_ballistic(impl):
    mod = load(impl)
    p = mod.position_probs(7)
    assert np.allclose(p[common.START + 1:], p[common.START - 1:0:-1])          # left-right symmetric
    assert common.spread(p) > common.spread(common.classical_probs(7)) + 1.0    # 3.84 vs 2.65


@pytest.mark.parametrize("impl", IMPLS)
def test_shift_alone_moves_one_site(impl):
    assert np.allclose(load(impl).position_probs(1), common.classical_probs(1))  # +-1 with 1/2 each


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_hidden_after_one_step(bug):
    assert np.allclose(load(bug).position_probs(1), common.quantum_probs(1))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_spreads_faster_than_classical(bug):
    p = load(bug).position_probs(5)
    assert common.spread(p) > common.spread(common.classical_probs(5))         # weak oracle passes


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_full_distribution(bug):
    mod = load(bug)
    p = mod.position_probs(2)
    assert not np.allclose(p, common.quantum_probs(2))
    assert p[common.START] < 1e-9                                               # never returns (should be 0.5)
    assert np.allclose(mod.position_probs(5), common.quantum_probs(5, coin_every_step=False))
