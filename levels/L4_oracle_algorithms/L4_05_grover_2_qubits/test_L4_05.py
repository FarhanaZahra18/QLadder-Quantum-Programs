"""Tests for L4-05. Run from the repo root:  pytest  (bitstrings qubit-0-first)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
MARKS = ["00", "01", "10", "11"]


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_diffusion_missing_h.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("w", MARKS)
def test_one_iteration_finds_w_with_certainty(impl, w):
    mod = load(impl)
    assert abs(mod.p_success(w) - 1) < 1e-9
    assert mod.counts(w, shots=200) == {w: 200}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("w", MARKS)
def test_zero_and_two_iterations_give_chance(impl, w):
    mod = load(impl)
    assert abs(mod.p_success(w, 0) - 0.25) < 1e-9     # no search yet
    assert abs(mod.p_success(w, 2) - 0.25) < 1e-9     # overshoot


def test_sign_flipped_diffusion_is_an_equivalent_mutant():
    """2|s><s| - I versus I - 2|s><s|: only a global phase (-1), so no test can tell them apart."""
    s = np.ones(4) / 2
    good = 2 * np.outer(s, s) - np.eye(4)
    flipped = np.eye(4) - 2 * np.outer(s, s)
    assert np.allclose(flipped, -good)
    oracle = np.diag([1, 1, -1, 1])                    # marks |10>
    assert np.allclose(np.abs(good @ oracle @ s) ** 2, np.abs(flipped @ oracle @ s) ** 2)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("w", MARKS)
def test_buggy_passes_better_than_chance_threshold(bug, w):
    assert load(bug).p_success(w) >= 0.25 - 1e-9         # weak oracle: "at least chance"


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_most_likely_check_for_00(bug):
    assert load(bug).most_likely("00") == "00"           # weak oracle + tie-breaking


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("w", MARKS)
def test_buggy_caught_by_exact_success_probability(bug, w):
    mod = load(bug)
    assert abs(mod.p_success(w) - 0.25) < 1e-9          # should be 1.0
    assert np.allclose(mod.probabilities(w), 0.25)       # nothing amplified
