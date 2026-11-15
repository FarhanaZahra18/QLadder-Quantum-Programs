"""Tests for L4-02. Run from the repo root:  pytest  (inputs q0..q2 qubit-0-first, q3 answer)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_missing_final_h_layer.py" for fw in ("qiskit", "pennylane", "cirq")]
FUNCS = common.FUNCTIONS
BALANCED = [f for f in FUNCS if common.kind(f) == "balanced"]


def test_function_set_is_valid():
    assert [common.kind(f) for f in FUNCS] == ["constant"] * 2 + ["balanced"] * 4


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", FUNCS)
def test_oracle_truth_table(impl, name):
    table = load(impl).oracle_truth(name)
    assert table == {format(k, "03b"): common.f(name, format(k, "03b")) for k in range(8)}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", FUNCS)
def test_one_query_classifies_with_certainty(impl, name):
    mod = load(impl)
    expected = 1.0 if common.kind(name) == "constant" else 0.0
    assert abs(mod.p_zero(name) - expected) < 1e-9
    assert mod.classify(name) == common.kind(name)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("s", ["100", "011", "111"])
def test_parity_returns_its_mask(impl, s):
    assert load(impl).input_distribution(f"parity_{s}") == {s: 1.0}


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", BALANCED)
def test_buggy_passes_balanced_only_tests(bug, name):
    assert load(bug).classify(name) == "balanced"           # weak test set: all balanced


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_constant_function(bug):
    mod = load(bug)
    assert mod.classify("const0") == "balanced"             # wrong: should be constant
    assert abs(mod.p_zero("const0") - 1 / 8) < 1e-9
