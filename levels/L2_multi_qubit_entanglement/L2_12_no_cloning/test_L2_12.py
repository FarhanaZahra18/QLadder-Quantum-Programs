"""Tests for L2-12. Run from the repo root:  pytest  (qubit-0-first)"""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
R = 1 / np.sqrt(2)
COPIES = {"0": True, "1": True, "+": False, "-": False, "+i": False}


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_weak_copy_check.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_only_basis_states_get_copied(impl):
    mod = load(impl)
    assert {s: mod.is_perfect_copy(s) for s in COPIES} == COPIES


@pytest.mark.parametrize("impl", IMPLS)
def test_copying_plus_gives_a_bell_state(impl):
    mod = load(impl)
    assert np.allclose(mod.clone_attempt("+"), [R, 0, 0, R], atol=1e-6)
    assert abs(common.fidelity(mod.clone_attempt("+"), mod.perfect_copy("+")) - 0.5) < 1e-6


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_check_is_caught(bug):
    mod = load(bug)
    assert mod.is_perfect_copy("+")  # the weak check wrongly says |+> was copied...
    assert {s: mod.is_perfect_copy(s) for s in COPIES} != COPIES
