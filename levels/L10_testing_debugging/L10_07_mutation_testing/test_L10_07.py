"""Tests for L10-07. Run from the repo root:  pytest"""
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
IMPLS = {fw: f"{fw}_impl.py" for fw in FWS}
BUGS = {fw: f"buggy/{fw}_buggy_equivalent_mutant_counted.py" for fw in FWS}
NAMES = [n for n, _ in common.mutants()]


@lru_cache(maxsize=None)
def rows(fw):
    """The mutant table, computed once per framework (the bug does not change it)."""
    return tuple(load(IMPLS[fw]).report())


def by_name(fw):
    return {r[0]: r for r in rows(fw)}


# --- the mutants ---------------------------------------------------------------------------------------
def test_mutant_count_and_names():
    assert len(NAMES) == 18 and len(set(NAMES)) == 18


def test_every_mutant_differs_from_program():
    assert all(m != common.PROGRAM for _, m in common.mutants())


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("fw", FWS)
def test_original_passes_both_suites(fw):
    m = load(IMPLS[fw])
    assert m.counts_suite_passes(common.PROGRAM) and m.state_suite_passes(common.PROGRAM)


@pytest.mark.parametrize("fw", FWS)
def test_equivalent_mutants_found(fw):
    assert {r[0] for r in rows(fw) if r[1]} == common.EXPECTED_EQUIVALENT


@pytest.mark.parametrize("fw", FWS)
def test_equivalent_mutant_cannot_be_killed(fw):
    r = by_name(fw)["rz -> p #4"]
    assert not r[2] and not r[3]


@pytest.mark.parametrize("fw", FWS)
@pytest.mark.parametrize("name", NAMES)
def test_state_suite_kills_every_non_equivalent_mutant(fw, name):
    r = by_name(fw)[name]
    assert r[3] is (not r[1])


@pytest.mark.parametrize("fw", FWS)
def test_counts_suite_misses_phase_only_mutants(fw):
    survivors = {r[0] for r in rows(fw) if not r[1] and not r[2]}
    assert survivors == common.EXPECTED_ONLY_STATE


@pytest.mark.parametrize("fw", FWS)
def test_mutation_scores(fw):
    m = load(IMPLS[fw])
    assert m.mutation_score(rows(fw), "counts") == pytest.approx(12 / 17)
    assert m.mutation_score(rows(fw), "state") == pytest.approx(1.0)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
def test_frameworks_agree(fw):
    assert rows(fw) == rows("qiskit")


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_in_mutant_table(fw):
    assert tuple(load(BUGS[fw]).report()) == rows(fw)


@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_by_ranking_of_suites(fw):
    m = load(BUGS[fw])
    assert m.mutation_score(rows(fw), "counts") < m.mutation_score(rows(fw), "state")


@pytest.mark.parametrize("fw", FWS)
def test_bug_hidden_without_equivalent_mutants(fw):
    rest = [r for r in rows(fw) if not r[1]]
    assert load(BUGS[fw]).mutation_score(rest, "state") == pytest.approx(1.0)


@pytest.mark.parametrize("fw", FWS)
def test_bug_caught_by_perfect_suite_below_one(fw):
    assert load(BUGS[fw]).mutation_score(rows(fw), "state") == pytest.approx(17 / 18)


@pytest.mark.parametrize("fw", FWS)
def test_bug_caught_by_exact_counts_score(fw):
    assert load(BUGS[fw]).mutation_score(rows(fw), "counts") == pytest.approx(12 / 18)
