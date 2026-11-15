"""Tests for L3-04. Run from the repo root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
TOL = 1e-9


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_t_instead_of_tdg.py" for fw in ("qiskit", "pennylane", "cirq")]
NAMES = ["S", "Z", "X", "Y", "CZ", "SWAP", "Toffoli"]
T_COUNTS = {"S": 2, "Z": 4, "X": 4, "Y": 8, "CZ": 0, "SWAP": 0, "Toffoli": 7}


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", NAMES)
def test_exact_construction(impl, name):
    mod = load(impl)
    assert mod.error(name) < TOL
    assert mod.gates_used(name) <= {"h", "t", "tdg", "cx"}      # only the universal set
    assert mod.t_count(name) == T_COUNTS[name]


def test_approximation_improves_but_never_exact():
    common = load("common.py")
    errs = [common.best_ht_word(common.rz(0.4), L)[1] for L in (5, 10, 15, 20)]
    assert all(a >= b for a, b in zip(errs, errs[1:]))           # longer words never worse
    assert errs[-1] < errs[0] / 5                                 # and clearly better
    assert errs[-1] > 0                                           # but still not exact


def test_reachable_gate_found_exactly():
    common = load("common.py")
    word, err = common.best_ht_word(common.rz(3.141592653589793 / 2), 4)   # Rz(pi/2) ~ S = TT
    assert err < TOL and word == "TT"


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_truth_table(bug):
    assert load(bug).classical_match("Toffoli")                   # weak oracle: bug invisible


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_unitary_check(bug):
    assert load(bug).error("Toffoli") > 0.1
