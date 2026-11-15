"""Tests for L3-08. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_carry_gate_order_swapped.py" for fw in ("qiskit", "pennylane", "cirq")]
BITS = (0, 1)


@pytest.mark.parametrize("impl", IMPLS)
def test_half_adder(impl):
    mod = load(impl)
    for a in BITS:
        for b in BITS:
            assert mod.half(a, b) == ((a + b) % 2, (a + b) // 2)


@pytest.mark.parametrize("impl", IMPLS)
def test_full_adder_all_8_inputs(impl):
    mod = load(impl)
    for a in BITS:
        for b in BITS:
            for c in BITS:
                assert mod.full(a, b, c) == ((a + b + c) % 2, (a + b + c) // 2)


@pytest.mark.parametrize("impl", IMPLS)
def test_two_bit_adder_all_16_and_a_restored(impl):
    mod = load(impl)
    for x in range(4):
        for y in range(4):
            assert mod.add2(x, y) == x + y
            assert mod.a_restored(x, y)


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_passes_small_numbers_and_doubling(bug):
    mod = load(bug)
    for x, y in [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (3, 3)]:
        assert mod.add2(x, y) == x + y                     # weak test set: bug invisible


@pytest.mark.parametrize("bug", BUGS)
def test_buggy_caught_when_top_bits_differ(bug):
    mod = load(bug)
    wrong = [(x, y) for x in range(4) for y in range(4) if mod.add2(x, y) != x + y]
    assert wrong == [(x, y) for x in range(4) for y in range(4) if (x >> 1) != (y >> 1)]
    assert mod.add2(1, 3) == 0                             # 1 + 3 gives 0 instead of 4
