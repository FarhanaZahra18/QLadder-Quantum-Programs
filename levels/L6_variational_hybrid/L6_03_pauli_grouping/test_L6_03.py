"""Tests for L6-03. Run from the repo root:  pytest  (q0-first labels and bitstrings)"""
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
BUGS = [f"buggy/{fw}_buggy_groups_non_qwc_terms.py" for fw in ("qiskit", "pennylane", "cirq")]
STATES = list(zip(common.STATE_NAMES, common.ANSATZ_PARAMS))


def test_commutation_rules():
    assert common.qubitwise_commute("ZZII", "IZZI")
    assert not common.qubitwise_commute("XXII", "YYII")
    assert common.commute("XXII", "YYII")                      # commute, but not qubit-wise
    assert not common.commute("XIII", "ZIII")


@pytest.mark.parametrize("impl", IMPLS)
def test_groups_are_qubit_wise_commuting_and_cover_all_terms(impl):
    groups = load(impl).group_terms()
    assert len(groups) == 3
    assert sorted(t for g in groups for t in g) == sorted(common.TERMS)
    for g in groups:
        for _, p in g:
            assert all(common.qubitwise_commute(p, q) for _, q in g)


def test_group_count_matches_framework_helpers():
    assert load("qiskit_impl.py").qiskit_group_count() == 3
    assert load("pennylane_impl.py").pennylane_group_count() == 3


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,prm", STATES)
def test_grouped_equals_exact(impl, name, prm):
    mod = load(impl)
    val, n = mod.grouped_expectation(*prm)
    assert n == 3
    assert val == pytest.approx(common.classical_expectation(*prm), abs=1e-9)
    assert mod.exact_expectation(*prm) == pytest.approx(common.classical_expectation(*prm), abs=1e-9)


@pytest.mark.parametrize("name,prm", STATES)
def test_frameworks_agree(name, prm):
    vals = [load(i).grouped_expectation(*prm)[0] for i in IMPLS]
    assert vals[1] == pytest.approx(vals[0], abs=1e-9) and vals[2] == pytest.approx(vals[0], abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_simple_hamiltonian_and_symmetric_states(bug):
    mod = load(bug)
    for _, prm in STATES:
        assert mod.grouped_expectation(*prm, terms=common.SIMPLE_TERMS)[0] == pytest.approx(
            common.classical_expectation(*prm, terms=common.SIMPLE_TERMS), abs=1e-9)
    for name, prm in STATES[2:]:                                # GHZ and |0000>: <XXII> = <YYII> = 0
        val, n = mod.grouped_expectation(*prm)
        assert n == 3 and val == pytest.approx(common.classical_expectation(*prm), abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_on_ansatz_states(bug):
    mod = load(bug)
    for name, prm in STATES[:2]:
        assert mod.grouped_expectation(*prm)[0] != pytest.approx(common.classical_expectation(*prm), abs=1e-2)
    assert any(not all(common.qubitwise_commute(p, q) for _, q in g) for g in mod.group_terms() for _, p in g)
