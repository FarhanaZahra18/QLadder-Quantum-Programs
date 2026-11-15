"""Tests for L3-03. Run from the repo root:  pytest  (q0,q1 inputs, q2 ancilla, q3 output)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
TOL = 1e-6


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_uncompute.py" for fw in ("qiskit", "pennylane", "cirq")]
AND = {"00": 0, "01": 0, "10": 0, "11": 1}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("uncompute", [True, False])
def test_output_is_and_either_way(impl, uncompute):
    mod = load(impl)
    for x, y in AND.items():
        assert abs(mod.output_p1(x, uncompute) - y) < TOL


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("x", ["00", "01", "10", "11", "++", "1+", "+0"])
def test_ancilla_clean_and_state_pure(impl, x):
    mod = load(impl)
    assert mod.ancilla_p1(x) < TOL
    assert abs(mod.kept_purity(x) - 1) < TOL


@pytest.mark.parametrize("impl", IMPLS)
def test_without_uncompute_garbage_entangles(impl):
    mod = load(impl)
    assert abs(mod.kept_purity("++", uncompute=False) - 0.625) < TOL
    assert abs(mod.kept_purity("1+", uncompute=False) - 0.5) < TOL
    assert abs(mod.kept_purity("11", uncompute=False) - 1) < TOL   # basis input: garbage but no entanglement


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_weak_tests(bug):
    mod = load(bug)
    for x, y in AND.items():
        assert abs(mod.output_p1(x) - y) < TOL                       # output-only oracle: bug invisible
    for x in ("00", "01", "10"):
        assert mod.ancilla_p1(x) < TOL                               # 3 of 4 basis inputs miss it too


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_ancilla_or_purity(bug):
    mod = load(bug)
    assert abs(mod.ancilla_p1("11") - 1) < TOL
    assert mod.kept_purity("++") < 1 - 0.1
