"""Tests for L3-05. Run from the repo root:  pytest  (q0 ancilla, q1 = a, q2 = b)"""
import importlib.util
from math import sqrt
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SHOTS = 4000


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_final_h.py" for fw in ("qiskit", "pennylane", "cirq")]
PAIRS = list(common.PAIRS)


def band(p0: float) -> float:
    """5 standard deviations of the estimate 2*P(0)-1 (tiny floor for P(0) = 1)."""
    return 5 * 2 * sqrt(p0 * (1 - p0) / SHOTS) + 1e-9


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", PAIRS)
def test_exact_p0_matches_formula(impl, pair):
    a, b = common.PAIRS[pair]
    assert abs(load(impl).p0(a, b) - common.p0_expected(a, b)) < 1e-6


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("pair", PAIRS)
@pytest.mark.parametrize("seed", [1, 42])
def test_sampled_overlap_within_band(impl, pair, seed):
    a, b = common.PAIRS[pair]
    est = load(impl).estimate_overlap(a, b, shots=SHOTS, seed=seed)
    assert abs(est - common.overlap_sq(a, b)) < band(common.p0_expected(a, b))


def test_overlap_is_symmetric():
    mod = load("qiskit_impl.py")
    a, b = common.PAIRS["random"]
    assert abs(mod.p0(a, b) - mod.p0(b, a)) < 1e-9


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("pair", ["orthogonal 0,1", "|+> vs |->"])
def test_buggy_hidden_by_orthogonal_pairs(bug, pair):
    a, b = common.PAIRS[pair]
    assert abs(load(bug).p0(a, b) - common.p0_expected(a, b)) < 1e-6     # weak test passes


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_identical_states(bug):
    a, b = common.PAIRS["identical"]
    assert abs(load(bug).p0(a, b) - 0.5) < 1e-6                          # should be 1.0
