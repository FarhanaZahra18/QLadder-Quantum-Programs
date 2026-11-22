"""Tests for L8-03. Run from the repo root:  pytest"""
import importlib.util
import math
from functools import lru_cache
from pathlib import Path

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
BUGS = [f"buggy/{fw}_buggy_code_order_swapped.py" for fw in FWS]


@pytest.mark.parametrize("impl", IMPLS)
def test_no_error(impl):
    for theta in common.THETAS:
        assert load(impl).success(theta) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("kind", common.ERRORS + ("u",))
@pytest.mark.parametrize("theta", [0.0, 1.2])
def test_any_single_qubit_error_on_any_qubit_is_corrected(impl, kind, theta):
    for qubit in range(common.N):
        assert load(impl).success(theta, kind, qubit) == pytest.approx(1.0), qubit


@pytest.mark.parametrize("impl", IMPLS)
def test_two_errors_can_defeat_the_code(impl):
    mod = load(impl)
    assert mod.two_errors(math.pi / 2, ("x", 0), ("x", 1)) == pytest.approx(0.0, abs=1e-9)   # = logical Z
    assert mod.two_errors(0.0, ("z", 0), ("z", 3)) == pytest.approx(0.0, abs=1e-9)           # = logical X


@pytest.mark.parametrize("impl", IMPLS)
def test_an_x_and_a_z_on_different_qubits_are_both_corrected(impl):
    assert load(impl).two_errors(1.2, ("x", 0), ("z", 4)) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_without_error(bug):
    for theta in common.THETAS:
        assert load(bug).success(theta) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_logical_zero(bug):
    for kind in common.ERRORS:
        for qubit in range(common.N):
            assert load(bug).success(0.0, kind, qubit) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_some_qubits(bug):
    for qubit in (4, 5, 7, 8):
        for kind in common.ERRORS:
            assert load(bug).success(1.2, kind, qubit) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_with_superposition_and_every_qubit(bug):
    assert load(bug).success(1.2, "x", 0) < 0.2
    assert load(bug).success(1.2, "z", 1) < 0.2
