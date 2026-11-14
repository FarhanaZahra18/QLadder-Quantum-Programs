"""Tests for L1-13. Run from the repo root:  pytest

A random number generator can't be tested on one value: we test the DISTRIBUTION.
6000 dice rolls should give each face about 1000 times (standard deviation ~29).
We accept 850-1150 per face. A biased generator (1500 for some faces) fails.
"""
import importlib.util
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).parent
ROLLS = 6000


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dice_is_fair(mod, seed=3) -> bool:
    rolls = mod.random_ints(ROLLS, 1, 6, seed=seed)
    counts = Counter(rolls)
    return (len(rolls) == ROLLS and set(counts) == set(range(1, 7))
            and all(850 <= counts[f] <= 1150 for f in range(1, 7)))


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_modulo_bias.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_bits_are_balanced(impl):
    bits = "".join(load(impl).sample_bitstrings(4, shots=2000, seed=5))
    assert 0.45 <= bits.count("1") / len(bits) <= 0.55


@pytest.mark.parametrize("impl", IMPLS)
def test_values_stay_in_range(impl):
    vals = load(impl).random_ints(500, 10, 20, seed=1)
    assert len(vals) == 500 and min(vals) >= 10 and max(vals) <= 20


@pytest.mark.parametrize("impl", IMPLS)
def test_dice_is_fair(impl):
    assert dice_is_fair(load(impl))


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    mod = load(bug)
    vals = mod.random_ints(500, 1, 6, seed=1)
    assert min(vals) >= 1 and max(vals) <= 6  # every single roll looks valid...
    assert not dice_is_fair(mod)              # ...but the distribution is biased
