"""Tests for L5-03. Run from the repo root:  pytest  (a on q0-q2, b on q3-q5, MSB first)"""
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
BUGS = [f"buggy/{fw}_buggy_rotation_index_reversed.py" for fw in ("qiskit", "pennylane", "cirq")]


@pytest.mark.parametrize("impl", IMPLS)
def test_all_64_sums_mod_8_and_a_unchanged(impl):
    mod = load(impl)
    for a in range(8):
        for b in range(8):
            assert mod.add(a, b) == (a, (a + b) % 8)


@pytest.mark.parametrize("impl", IMPLS)
def test_superposed_a_gives_entangled_sums(impl):
    assert load(impl).add_superposed_a(5) == {"000101": 0.5, "001110": 0.5}


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("a,b", [(0, 3), (2, 3), (5, 2), (7, 1), (2, 6)])
def test_buggy_hidden_by_palindromic_a(bug, a, b):
    assert load(bug).add(a, b)[1] == (a + b) % 8


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_asymmetric_a(bug):
    mod = load(bug)
    assert mod.add(1, 1)[1] == 5                         # adds reverse(001) = 100 = 4
    wrong = sorted({a for a in range(8) for b in range(8) if mod.add(a, b)[1] != (a + b) % 8})
    assert wrong == [1, 3, 4, 6]
