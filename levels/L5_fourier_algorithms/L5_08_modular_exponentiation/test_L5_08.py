"""Tests for L5-08. Run from the repo root:  pytest  (work register MSB first)"""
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
BUGS = [f"buggy/{fw}_buggy_negation_step_missing.py" for fw in ("qiskit", "pennylane", "cirq")]
ALL_A = [1, 2, 4, 7, 8, 11, 13, 14]


def test_recipe_is_correct_classically():
    for a, (k, neg) in common.RECIPE.items():
        for y in common.GROUP:
            b = format(y, "04b")
            v = int(b[k:] + b[:k], 2)
            assert (15 - v if neg else v) == (a * y) % 15


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", ALL_A)
def test_gate_multiplication_table(impl, a):
    mod = load(impl)
    assert mod.mult_table(a) == {y: (a * y) % 15 for y in common.GROUP}
    assert mod.mult_table(a, ctrl_on=False) == {y: y for y in common.GROUP}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("a", common.BASES)
def test_shor_with_gate_level_oracle(impl, a):
    mod = load(impl)
    p = mod.phase_probs(a)
    r = common.true_order(a)
    assert [m for m in range(16) if p[m] > 1e-9] == list(range(0, 16, 16 // r))
    assert mod.p_order_right(a) == (0.75 if r == 4 else 0.5)


def test_gate_counts():
    mod = load("qiskit_impl.py")
    assert mod.gate_counts(2) == {"cswap": 3}
    assert mod.gate_counts(7) == {"cswap": 9, "cx": 4}


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("a", [2, 4, 7, 8, 11, 13])
def test_buggy_passes_end_to_end_shor(bug, a):
    r = common.true_order(a)
    assert load(bug).p_order_right(a) == (0.75 if r == 4 else 0.5)     # identical to the correct code


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_multiplication_unit_test(bug):
    mod = load(bug)
    assert mod.mult_table(7)[1] == 8                                     # 7 x 1 should be 7
    assert mod.mult_table(2) == {y: (2 * y) % 15 for y in common.GROUP}  # no negation needed: fine
    assert mod.p_order_right(14) == 0.0                                  # the one base where it shows end to end
