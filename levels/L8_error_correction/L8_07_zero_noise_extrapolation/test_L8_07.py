"""Tests for L8-07. Run from the repo root:  pytest"""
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
def zne(relpath: str, p1=None):
    mod = load(relpath)
    return mod.zne() if p1 is None else mod.zne(p1=p1)


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_folding_uneven.py" for fw in FWS]


def test_richardson_is_exact_for_a_parabola():
    assert common.richardson([1, 3, 5], [2 - 0.1 * s + 0.01 * s ** 2 for s in (1, 3, 5)]) == pytest.approx(2.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_folding_keeps_the_ideal_result(impl):
    mod = load(impl)
    for s in common.SCALES:
        assert len(mod.fold(common.OPS, s)) == s * len(common.OPS)
        assert mod.noisy(mod.fold(common.OPS, s), 0.0, 0.0) == pytest.approx(mod.ideal(), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_frameworks_agree(impl):
    assert zne(impl)["values"] == pytest.approx(zne("qiskit_impl.py")["values"], abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_noise_grows_with_scale(impl):
    v = zne(impl)["values"]
    assert abs(v[1]) > abs(v[3]) > abs(v[5])


@pytest.mark.parametrize("impl", IMPLS)
def test_zne_recovers_the_ideal(impl):
    r, ideal = zne(impl), load(impl).ideal()
    raw = abs(r["values"][1] - ideal)
    assert raw > 0.05
    assert abs(r["richardson"] - ideal) < 0.003
    assert abs(r["linear"] - ideal) < raw / 2


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_with_two_qubit_noise_only(bug):
    assert abs(zne(bug, 0.0)["richardson"] - load(bug).ideal()) < 0.003


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_noise_grows_check(bug):
    v = zne(bug)["values"]
    assert abs(v[1]) > abs(v[3]) > abs(v[5])


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_with_one_qubit_noise(bug):
    assert abs(zne(bug)["richardson"] - load(bug).ideal()) > 0.005
    assert len(load(bug).fold(common.OPS, 3)) < 3 * len(common.OPS)            # not every gate tripled
