"""Tests for L9-08. Run from the repo root:  pytest"""
import importlib.util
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


common = load("common.py")
IMPLS = [f"{fw}_impl.py" for fw in FWS]
BUGS = [f"buggy/{fw}_buggy_kraus_not_complete.py" for fw in FWS]
CH = list(common.CHANNELS.items())
INPUTS = tuple(common.INPUTS)
AD = "amplitude_damping"
G = common.CHANNELS[AD]
OTHERS = [(n, p) for n, p in CH if n != AD]


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,p", CH)
def test_kraus_operators_are_complete(impl, name, p):
    assert np.allclose(common.completeness(load(impl).kraus_ops(name, p)), np.eye(2))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,p", CH)
@pytest.mark.parametrize("inp", INPUTS)
def test_matches_builtin_channel(impl, name, p, inp):
    m = load(impl)
    assert np.allclose(m.apply(name, p, inp), m.native(name, p, inp), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,p", CH)
@pytest.mark.parametrize("inp", INPUTS)
def test_bloch_vector_map(impl, name, p, inp):
    m = load(impl)
    r_in = common.bloch(m.input_state(inp))
    assert np.allclose(common.bloch(m.apply(name, p, inp)), common.predicted_bloch(name, p, r_in), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name,p", CH)
@pytest.mark.parametrize("inp", INPUTS)
def test_output_is_a_state(impl, name, p, inp):
    rho = load(impl).apply(name, p, inp)
    assert np.trace(rho).real == pytest.approx(1.0) and np.linalg.eigvalsh(rho).min() > -1e-12


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("inp", INPUTS)
def test_dilation_equals_kraus(impl, inp):
    m = load(impl)
    assert np.allclose(m.dilation(G, inp), m.apply(AD, G, inp), atol=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
def test_full_damping_resets_to_zero(impl):
    assert np.allclose(load(impl).apply(AD, 1.0, "generic"), np.diag([1, 0]), atol=1e-9)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("inp", INPUTS)
def test_frameworks_agree_on_inputs(fw, inp):
    assert np.allclose(load(f"{fw}_impl.py").input_state(inp), load("qiskit_impl.py").input_state(inp), atol=1e-9)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name,p", OTHERS)
@pytest.mark.parametrize("inp", INPUTS)
def test_bug_hidden_for_other_channels(bug, name, p, inp):
    m = load(bug)
    assert np.allclose(m.apply(name, p, inp), m.native(name, p, inp), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_for_ground_state(bug):
    m = load(bug)
    assert np.allclose(m.apply(AD, G, "0"), m.native(AD, G, "0"), atol=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("g", (0.0, 1.0))
@pytest.mark.parametrize("inp", INPUTS)
def test_bug_hidden_at_endpoints(bug, g, inp):
    m = load(bug)                                                 # PennyLane's AmplitudeDamping(1.0) leaves ~4e-8
    assert np.allclose(m.apply(AD, g, inp), m.native(AD, g, inp), atol=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_completeness(bug):
    assert not np.allclose(common.completeness(load(bug).kraus_ops(AD, G)), np.eye(2))


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("inp", ("1", "+", "generic"))
def test_bug_caught_by_trace(bug, inp):
    assert np.trace(load(bug).apply(AD, G, inp)).real < 0.99


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_dilation(bug):
    m = load(bug)
    assert not np.allclose(m.dilation(G, "1"), m.apply(AD, G, "1"), atol=1e-3)
