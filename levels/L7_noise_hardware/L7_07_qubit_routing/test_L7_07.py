"""Tests for L7-07. Run from the repo root:  pytest  (q0-first)"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
FWS = ("qiskit", "pennylane", "cirq")


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@lru_cache(maxsize=None)
def rep(relpath: str):
    return load(relpath).report()


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_swap_on_non_neighbours.py" for fw in FWS]


def test_router_by_hand():
    # cx(0,3): control walks 0 -> 1 -> 2 (2 SWAPs); cx(1,3): logical 1 is then on 0 and walks to 2 (2 SWAPs)
    routed, layout = common.route()
    assert sum(op[0] == "swap" for op in routed) == 4
    assert layout == [1, 2, 0, 3]
    assert [op for op in routed if op[0] != "swap"][1] == ("cx", 2, 3)


def test_layout_matrix_is_a_permutation():
    m = common.layout_matrix([1, 2, 0, 3])
    assert np.allclose(m @ m.T, np.eye(16))
    assert m[0b0100, 0b1000] == 1                      # logical q0 = 1 ends up on physical q1


@pytest.mark.parametrize("impl", IMPLS)
def test_all_two_qubit_gates_on_neighbours(impl):
    assert common.coupled(rep(impl)["pairs"])


@pytest.mark.parametrize("impl", IMPLS)
def test_routed_equals_program_after_layout(impl):
    assert rep(impl)["equivalent"]


@pytest.mark.parametrize("impl", IMPLS)
def test_equivalence_check_rejects_wrong_layout(impl):
    mod = load(impl)
    routed, layout = common.route()
    wrong = common.layout_matrix(list(range(common.N))) @ mod.unitary(common.PROGRAM)   # control: layout forgotten
    assert not common.same_up_to_phase(wrong, mod.unitary(routed))


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_cnot_check_and_simulation(bug):
    r = rep(bug)
    assert r["equivalent"]                             # simulators connect every qubit pair
    assert common.coupled(r["cx_pairs"])               # checking only the CNOTs misses it


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_when_swaps_are_checked(bug):
    r = rep(bug)
    assert not common.coupled(r["pairs"])
    assert r["swaps"] < 4                              # fewer SWAPs than a line device allows
