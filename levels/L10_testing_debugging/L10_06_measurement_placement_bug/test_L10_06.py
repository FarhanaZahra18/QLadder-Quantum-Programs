"""Tests for L10-06. Run from the repo root:  pytest"""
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


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_missing_measurement.py" for fw in FWS]
BELL = tuple(common.BELL)


@lru_cache(maxsize=None)
def counts(path, bell, extra=False):
    return load(path).counts(bell, extra)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bell", BELL)
def test_bell_measurement_is_deterministic(impl, bell):
    assert counts(impl, bell) == {common.EXPECTED[bell]: common.SHOTS}


@pytest.mark.parametrize("impl", IMPLS)
def test_four_bell_states_are_distinguished(impl):
    assert len({next(iter(counts(impl, b))) for b in BELL}) == 4


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bell", BELL)
def test_extra_measurement_randomises_q0(impl, bell):
    f = common.fractions(counts(impl, bell, extra=True))
    p0 = sum(v for k, v in f.items() if k[0] == "1")
    assert 0.44 < p0 < 0.56


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bell", BELL)
def test_extra_measurement_keeps_q1(impl, bell):
    assert all(k[1] == common.EXPECTED[bell][1] for k in counts(impl, bell, extra=True))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("bell", BELL)
def test_keys_have_two_bits_and_counts_add_up(impl, bell):
    c = counts(impl, bell, extra=True)
    assert all(len(k) == 2 for k in c) and sum(c.values()) == common.SHOTS


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("bell", common.PHI)
def test_bug_hidden_for_phi_states(bug, bell):
    assert counts(bug, bell) == {common.EXPECTED[bell]: common.SHOTS}


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("bell", BELL)
def test_bug_hidden_by_determinism_and_format(bug, bell):
    c = counts(bug, bell)
    assert len(c) == 1 and all(len(k) == 2 for k in c) and sum(c.values()) == common.SHOTS


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("bell", common.PHI)
def test_bug_hidden_in_extra_measurement_demo(bug, bell):
    f = common.fractions(counts(bug, bell, extra=True))
    assert 0.44 < sum(v for k, v in f.items() if k[0] == "1") < 0.56


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("bell", common.PSI)
def test_bug_caught_by_psi_states(bug, bell):
    (key,) = counts(bug, bell)
    assert key[1] == "0" and key != common.EXPECTED[bell]


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_distinguishing_all_four(bug):
    assert len({next(iter(counts(bug, b))) for b in BELL}) == 2
