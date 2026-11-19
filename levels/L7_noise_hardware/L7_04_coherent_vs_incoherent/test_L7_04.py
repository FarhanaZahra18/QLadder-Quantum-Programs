"""Tests for L7-04. Run from the repo root:  pytest"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


@lru_cache(maxsize=None)
def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common.py")
IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_coherent_error_labelled_random.py" for fw in ("qiskit", "pennylane", "cirq")]


@lru_cache(maxsize=None)
def table(path: str):
    return load(path).table()


def test_same_one_gate_error():
    assert common.classical_coherent(1) == pytest.approx(common.P)
    assert common.classical_incoherent(1) == pytest.approx(common.P)


@pytest.mark.parametrize("impl", IMPLS)
def test_infidelities_match_formulas(impl):
    t = table(impl)
    for n in common.NS:
        assert t["coherent"][n] == pytest.approx(common.classical_coherent(n), abs=1e-10)
        assert t["incoherent"][n] == pytest.approx(common.classical_incoherent(n), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
def test_purity_tells_them_apart(impl):
    mod = load(impl)
    for n in common.NS:
        assert common.purity(mod.run("coherent", n)) == pytest.approx(1.0)
    assert common.purity(mod.run("incoherent", 8)) < 0.9


@pytest.mark.parametrize("impl", IMPLS)
def test_classification(impl):
    t = table(impl)
    assert common.classify(t["coherent"]) == "coherent" and common.classify(t["incoherent"]) == "incoherent"
    assert common.growth_exponent(t["coherent"]) == pytest.approx(1.9, abs=0.05)
    assert common.growth_exponent(t["incoherent"]) == pytest.approx(0.97, abs=0.05)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_one_gate_check(bug):
    t = table(bug)
    assert t["coherent"][1] == pytest.approx(common.P)
    assert t["incoherent"] == pytest.approx(table("qiskit_impl.py")["incoherent"])


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught(bug):
    t = table(bug)
    assert common.classify(t["coherent"]) == "incoherent"
    assert t["coherent"][8] == pytest.approx(common.classical_incoherent(8), abs=1e-10)          # 0.075, not 0.516
    assert common.purity(load(bug).run("coherent", 8)) < 0.9
