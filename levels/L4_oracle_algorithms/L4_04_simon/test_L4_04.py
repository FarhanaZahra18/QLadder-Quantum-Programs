"""Tests for L4-04. Run from the repo root:  pytest  (bitstrings qubit-0-first)"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def load(relpath: str):
    spec = importlib.util.spec_from_file_location(relpath.replace("/", "_"), HERE / relpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IMPLS = ["qiskit_impl.py", "pennylane_impl.py", "cirq_impl.py"]
BUGS = [f"buggy/{fw}_buggy_dot_product_not_mod2.py" for fw in ("qiskit", "pennylane", "cirq")]
SECRETS = ["110", "101", "011", "111", "100", "010", "001", "000"]


def xor(a, b):
    return "".join(str(int(x) ^ int(y)) for x, y in zip(a, b))


def dot2(a, b):
    return sum(int(x) * int(y) for x, y in zip(a, b)) % 2


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("secret", SECRETS)
def test_oracle_has_the_promised_structure(impl, secret):
    f = load(impl).oracle_table(secret)
    for x in f:
        same = [x2 for x2 in f if f[x2] == f[x]]
        assert sorted(same) == sorted({x, xor(x, secret)})      # 2-to-1 (or 1-to-1 when s = 000)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("secret", SECRETS)
def test_every_measured_y_is_orthogonal_to_s(impl, secret):
    assert all(dot2(y, secret) == 0 for y in load(impl).sample_ys(secret))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("secret", SECRETS)
@pytest.mark.parametrize("seed", [1, 42])
def test_recovers_secret(impl, secret, seed):
    assert load(impl).simon(secret, shots=20, seed=seed) == secret


@pytest.mark.parametrize("impl", IMPLS)
def test_classical_solver_on_its_own(impl):
    mod = load(impl)
    assert mod.find_secret(["001", "110"], 3) == "110"
    assert mod.find_secret(["001"], 3) == "?"                      # too few equations
    assert mod.find_secret(["100", "010", "001"], 3) == "000"      # full rank: no period


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("secret", ["100", "010", "001", "000"])
def test_buggy_hidden_by_single_bit_secrets(bug, secret):
    assert load(bug).simon(secret) == secret


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_by_solver_unit_test_and_heavier_secret(bug):
    mod = load(bug)
    assert mod.find_secret(["001", "110"], 3) != "110"            # 110.110 = 2, not 0
    assert mod.simon("110") == "000"                               # wrongly claims f is one-to-one
