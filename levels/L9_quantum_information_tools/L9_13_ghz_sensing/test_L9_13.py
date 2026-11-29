"""Tests for L9-13. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_phase_misses_qubit_0.py" for fw in FWS]
NS = common.N_VALUES


@lru_cache(maxsize=None)
def fisher(path, kind, n):
    return load(path).fisher(kind, n)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", NS)
def test_product_probe_standard_quantum_limit(impl, n):
    fq, fc = fisher(impl, "product", n)
    assert fq == pytest.approx(n, rel=1e-5) and fc == pytest.approx(n, rel=1e-5)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", NS)
def test_ghz_probe_heisenberg_limit(impl, n):
    fq, fc = fisher(impl, "ghz", n)
    assert fq == pytest.approx(n ** 2, rel=1e-5) and fc == pytest.approx(n ** 2, rel=1e-5)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", NS)
@pytest.mark.parametrize("phi", common.PHIS)
def test_ghz_fringe(impl, n, phi):
    assert load(impl).readout_probs("ghz", n, phi)[0] == pytest.approx(common.ghz_fringe(n, phi), abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("n", NS)
def test_states_are_normalised(impl, n):
    for kind in ("product", "ghz"):
        v = load(impl).state(kind, n, common.PHI)
        assert np.vdot(v, v).real == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_ghz_advantage_grows_like_n(impl):
    ratios = [fisher(impl, "ghz", n)[0] / fisher(impl, "product", n)[0] for n in NS]
    assert np.allclose(ratios, NS, rtol=1e-5)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("n", NS)
def test_frameworks_agree(fw, n):
    a = load("qiskit_impl.py").state("ghz", n, common.PHI)
    b = load(f"{fw}_impl.py").state("ghz", n, common.PHI)
    assert abs(np.vdot(a, b)) == pytest.approx(1.0)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("n", (3, 4))
def test_bug_hidden_by_ghz_beating_product(bug, n):
    assert fisher(bug, "ghz", n)[0] > fisher(bug, "product", n)[0]


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("n", (2, 3, 4))
@pytest.mark.parametrize("kind", ("product", "ghz"))
def test_bug_hidden_by_optimal_readout(bug, n, kind):
    fq, fc = fisher(bug, kind, n)
    assert fc == pytest.approx(fq, rel=1e-5)                     # the readout is still optimal


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("n", NS)
def test_bug_hidden_at_zero_phase(bug, n):
    assert load(bug).readout_probs("ghz", n, 0.0)[0] == pytest.approx(1.0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("n", (2, 3, 4))
def test_bug_caught_by_heisenberg_value(bug, n):
    assert fisher(bug, "ghz", n)[0] == pytest.approx((n - 1) ** 2, rel=1e-5)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_single_qubit_ramsey(bug):
    assert fisher(bug, "product", 1)[0] == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_fringe_period(bug):
    assert load(bug).readout_probs("ghz", 4, np.pi / 4)[0] != pytest.approx(common.ghz_fringe(4, np.pi / 4), abs=1e-3)
