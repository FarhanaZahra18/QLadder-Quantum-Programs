"""Tests for L4-01. Run from the repo root:  pytest  (q0 input x, q1 answer y; qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_oracle_input_not_restored.py" for fw in ("qiskit", "pennylane", "cirq")]
FUNCS = {"const0": (0, 0), "const1": (1, 1), "identity": (0, 1), "not": (1, 0)}


def expected_table(f):
    """|x>|y> -> |x>|y XOR f(x)>"""
    return {f"{x}{y}": f"{x}{y ^ FUNCS[f][x]}" for x in (0, 1) for y in (0, 1)}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("f", list(FUNCS))
def test_deutsch_classifies_with_certainty(impl, f):
    mod = load(impl)
    balanced = FUNCS[f][0] != FUNCS[f][1]
    assert abs(mod.p_balanced(f) - (1.0 if balanced else 0.0)) < 1e-9
    assert mod.deutsch(f) == ("balanced" if balanced else "constant")


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("f", list(FUNCS))
def test_oracle_truth_table(impl, f):
    assert load(impl).oracle_table(f) == expected_table(f)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_end_to_end_test(bug):
    mod = load(bug)
    assert [mod.deutsch(f) for f in FUNCS] == ["constant", "constant", "balanced", "balanced"]


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_oracle_unit_test(bug):
    mod = load(bug)
    assert mod.oracle_table("identity") == expected_table("identity")   # other oracles fine
    table = mod.oracle_table("not")
    assert table != expected_table("not")
    assert all(out[0] != inp[0] for inp, out in table.items())         # input x got flipped
