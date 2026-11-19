"""Tests for L7-08. Run from the repo root:  pytest"""
import importlib.util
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


@lru_cache(maxsize=None)
def rep(relpath: str, which: str = "PROGRAM"):
    return load(relpath).report(getattr(common, which))


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_width_counted_as_depth.py" for fw in FWS]
AFTER_DEPTH = {"qiskit_impl.py": 2, "pennylane_impl.py": 2, "cirq_impl.py": 3}   # Cirq keeps CZ and a PhXZ after it


def test_hand_depth():
    assert common.depth(common.PROGRAM) == 7
    assert common.depth(common.GHZ) == 3
    assert common.depth([("h", 0), ("h", 1), ("h", 2)]) == 1          # parallel gates share a layer


@pytest.mark.parametrize("impl", IMPLS)
def test_before_matches_hand_count(impl):
    assert rep(impl)["before"] == {"depth": 7, "width": 3, "size": 11}


@pytest.mark.parametrize("impl", IMPLS)
def test_optimisation_reduces_depth_and_size(impl):
    r = rep(impl)
    assert r["after"]["depth"] == AFTER_DEPTH[impl] < r["before"]["depth"]
    assert r["after"]["size"] == 4
    assert r["after"]["width"] == 3                                     # width never changes here


@pytest.mark.parametrize("impl", IMPLS)
def test_optimised_circuit_is_equivalent(impl):
    assert rep(impl)["equivalent"]


@pytest.mark.parametrize("impl", IMPLS)
def test_ghz_depth(impl):
    assert rep(impl, "GHZ")["before"]["depth"] == common.depth(common.GHZ)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_weak_checks(bug):
    assert rep(bug, "GHZ")["before"]["depth"] == 3                     # depth = width by coincidence
    r = rep(bug)
    assert r["after"]["depth"] <= r["before"]["depth"]                 # "optimisation never makes it deeper"
    assert r["equivalent"]


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_hand_count(bug):
    r = rep(bug)
    assert r["before"]["depth"] != 7
    assert not r["after"]["depth"] < r["before"]["depth"]              # no reduction is seen at all
