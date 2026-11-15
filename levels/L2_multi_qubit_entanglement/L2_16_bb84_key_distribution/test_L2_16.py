"""Tests for L2-16. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_no_sifting.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_no_eve_gives_identical_keys(impl):
    r = load(impl).run(n=2000, eve=False, seed=3)
    assert r["qber"] == 0 and np.array_equal(r["alice_key"], r["bob_key"])
    assert 0.45 <= r["sift_fraction"] <= 0.55  # bases match ~half the time


@pytest.mark.parametrize("impl", IMPLS)
def test_eve_is_detected(impl):
    r = load(impl).run(n=2000, eve=True, seed=3)
    assert 0.18 <= r["qber"] <= 0.32  # intercept-resend causes ~25% errors


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_version_is_caught(bug):
    r = load(bug).run(n=2000, eve=False, seed=3)
    assert r["qber"] > 0.15  # raises the alarm with no eavesdropper present
