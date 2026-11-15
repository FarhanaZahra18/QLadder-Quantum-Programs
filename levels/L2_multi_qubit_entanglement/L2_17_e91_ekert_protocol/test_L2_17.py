"""Tests for L2-17. Run from the repo root:  pytest

S is estimated from ~440 rounds per angle pair, so it wobbles by about +-0.1 around the true value."""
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


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_wrong_angles.py" for fw in ("qiskit", "pennylane", "cirq")]


def secure(r) -> bool:
    return r["S"] > 2.4 and r["qber"] < 0.05  # Bell violation + clean key


@pytest.mark.parametrize("impl", IMPLS)
def test_no_eve_violates_chsh_and_gives_identical_keys(impl):
    r = load(impl).run(n=4000, eve=False, seed=5)
    assert 2.6 <= r["S"] <= 3.06            # 2*sqrt(2) = 2.83, plus sampling noise
    assert r["qber"] == 0 and np.array_equal(r["alice_key"], r["bob_key"])
    assert secure(r)


@pytest.mark.parametrize("impl", IMPLS)
def test_eve_breaks_the_bell_violation(impl):
    r = load(impl).run(n=4000, eve=True, seed=5)
    assert r["S"] < 1.8 and r["qber"] > 0.2
    assert not secure(r)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    r = load(bug).run(n=4000, eve=False, seed=5)
    assert not secure(r)  # false alarm: no Eve, yet it looks insecure
