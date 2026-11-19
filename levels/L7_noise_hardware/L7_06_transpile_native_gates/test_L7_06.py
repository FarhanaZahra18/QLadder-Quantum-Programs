"""Tests for L7-06. Run from the repo root:  pytest"""
import importlib.util
import warnings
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
def compiled_report(relpath: str):
    mod = load(relpath)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mod.report(mod.compile_program())


common = load("common.py")
IMPLS = {fw: f"{fw}_impl.py" for fw in FWS}
BUGS = {fw: f"buggy/{fw}_buggy_coupling_map_ignored.py" for fw in FWS}


def test_coupling_check_itself():
    assert common.coupled([(0, 1), (2, 1)])
    assert not common.coupled([(0, 1), (0, 2)])          # control: q0-q2 is not an edge


@pytest.mark.parametrize("fw", FWS)
def test_only_native_gates(fw):
    assert compiled_report(IMPLS[fw])["gates"] <= common.NATIVE[fw]


@pytest.mark.parametrize("fw", FWS)
def test_two_qubit_gates_on_coupled_pairs(fw):
    r = compiled_report(IMPLS[fw])
    assert r["two_qubit_count"] > 0
    assert common.coupled(r["two_qubit_pairs"])


@pytest.mark.parametrize("fw", FWS)
def test_compiled_equals_program(fw):
    assert compiled_report(IMPLS[fw])["equivalent"]


def test_routing_costs_extra_two_qubit_gates():
    # unrouted: Toffoli (6 two-qubit gates) + 1 CNOT = 7 (Cirq's CZ synthesis uses 9). Routing must add some.
    for fw in FWS:
        assert compiled_report(IMPLS[fw])["two_qubit_count"] > compiled_report(BUGS[fw])["two_qubit_count"]


def test_equivalence_check_rejects_a_wrong_circuit():
    # control: one extra X gate must make each framework's equivalence check fail
    q = load(IMPLS["qiskit"])
    wrong = q.compile_program()
    wrong.x(0)
    assert not q.report(wrong)["equivalent"]

    p = load(IMPLS["pennylane"])
    import pennylane as qml
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        u_orig = qml.matrix(p.ORIGINAL, wire_order=[0, 1, 2])()
        u_comp = qml.matrix(p.compile_program(), wire_order=[0, 1, 2])()
    x0 = np.kron(np.array([[0, 1], [1, 0]]), np.eye(4))
    assert p.equivalent(u_orig, u_comp) is not None
    assert p.equivalent(u_orig, x0 @ u_comp) is None

    c = load(IMPLS["cirq"])
    import cirq
    compiled, initial, final = c.compile_program()
    assert not c.equivalent(compiled + cirq.Circuit(cirq.X(c.Q[0])), initial, final)


@pytest.mark.parametrize("fw", FWS)
def test_bug_is_hidden_by_gate_set_and_simulation(fw):
    r = compiled_report(BUGS[fw])
    assert r["gates"] <= common.NATIVE[fw]               # still native
    assert r["equivalent"]                               # still does the right thing in simulation


@pytest.mark.parametrize("fw", FWS)
def test_bug_is_caught_by_coupling_check(fw):
    r = compiled_report(BUGS[fw])
    assert not common.coupled(r["two_qubit_pairs"])
    assert (0, 2) in r["two_qubit_pairs"] or (2, 0) in r["two_qubit_pairs"]
