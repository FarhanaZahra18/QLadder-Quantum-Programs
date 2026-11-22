"""Tests for L8-04. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_wrong_stabiliser.py" for fw in FWS]


def bits(n) -> list:
    return [bool(n & w) for w in common.WEIGHTS]


def test_syndrome_decoding_is_binary():
    assert common.decode_syndrome([False] * 3) is None
    for q in range(common.N):
        assert common.decode_syndrome(bits(q + 1)) == q


def test_logical_x_commutes_with_every_stabiliser():
    for support in common.PIVOTS.values():
        assert len(set(support) & set(common.LOGICAL_X)) % 2 == 0


def test_stabilisers_commute_and_hold_on_code_states():
    q = load("qiskit_impl.py")
    assert q.stabilisers_commute()
    from qiskit.quantum_info import Statevector
    st = Statevector(q.build_circuit(1.2, None))
    for k in "XZ":
        for s in q.SUPPORTS:
            assert st.expectation_value(q.pauli(k, s)).real == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("kind", common.ERRORS)
def test_syndrome_is_the_qubit_number(impl, kind):
    mod = load(impl)
    for qubit in range(common.N):
        if impl.startswith("qiskit"):
            from qiskit.quantum_info import Statevector
            z_bits, x_bits = mod.syndrome(Statevector(mod.build_circuit(1.2, kind, qubit)))
        else:
            z_bits, x_bits = mod.syndrome(1.2, kind, qubit)
        assert z_bits == (bits(qubit + 1) if kind in "xy" else [False] * 3)
        assert x_bits == (bits(qubit + 1) if kind in "zy" else [False] * 3)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("kind", (None,) + common.ERRORS)
@pytest.mark.parametrize("theta", common.THETAS)
def test_every_single_pauli_error_is_corrected(impl, kind, theta):
    for qubit in range(common.N):
        assert load(impl).success(theta, kind, qubit) == pytest.approx(1.0), qubit


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_without_error_and_for_most_x_errors(bug):
    mod = load(bug)
    for theta in common.THETAS:
        assert mod.success(theta) == pytest.approx(1.0)
    for qubit in range(1, common.N):
        assert mod.success(1.2, "x", qubit) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_z_errors_on_logical_zero(bug):
    for qubit in range(common.N):
        assert load(bug).success(0.0, "z", qubit) == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_x_on_q0_and_z_on_superposition(bug):
    mod = load(bug)
    assert mod.success(0.0, "x", 0) < 0.01
    assert mod.success(1.2, "z", 6) < 0.2


def test_bug_caught_by_stabiliser_check():
    b = load("buggy/qiskit_buggy_wrong_stabiliser.py")
    from qiskit.quantum_info import Statevector
    st = Statevector(b.build_circuit(1.2, None))
    assert st.expectation_value(b.pauli("Z", b.SUPPORTS[2])).real == pytest.approx(0.0, abs=1e-9)   # not +1
