"""Tests for L9-14. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_angle_not_adapted.py" for fw in FWS]
GRAPHS = tuple(common.GRAPHS)
ANGLES = common.ANGLE_SETS
GENERIC = [a for a in ANGLES if a[1] % np.pi > 1e-9]               # theta_2 not 0 or pi
TRIVIAL = [a for a in ANGLES if a[1] % np.pi < 1e-9]
INPUTS = tuple(common.INPUTS)


@lru_cache(maxsize=None)
def fids(path, angles, inp):
    return load(path).mbqc_fidelities(angles, inp)


# --- graph states --------------------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", GRAPHS)
def test_graph_stabilizers_are_plus_one(impl, name):
    assert np.allclose(load(impl).stabilizer_values(name), 1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_star_graph_is_ghz_up_to_local_h(impl):
    psi = load(impl).graph_state("star")
    hh = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    local = np.kron(np.eye(2), np.kron(hh, np.kron(hh, hh)))
    ghz = np.zeros(16)
    ghz[0] = ghz[15] = 2 ** -0.5
    assert common.state_fidelity(local @ psi, ghz) == pytest.approx(1.0)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("name", GRAPHS)
def test_graph_states_are_normalised(impl, name):
    v = load(impl).graph_state(name)
    assert np.vdot(v, v).real == pytest.approx(1.0)


# --- MBQC ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("angles", ANGLES)
@pytest.mark.parametrize("inp", INPUTS)
def test_every_branch_gives_the_target(impl, angles, inp):
    assert min(fids(impl, angles, inp).values()) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("angles", ANGLES)
def test_branches_are_equally_likely(impl, angles):
    m = load(impl)
    assert np.allclose([m.run_branch(angles, b, "generic")[0] for b in common.BRANCHES], 1 / 8)


@pytest.mark.parametrize("impl", IMPLS)
def test_zero_angles_apply_hadamard(impl):
    assert np.allclose(common.target_unitary((0, 0, 0)), np.array([[1, 1], [1, -1]]) / np.sqrt(2))
    _, out = load(impl).run_branch((0, 0, 0), (0, 0, 0), "0")
    assert common.state_fidelity(out, np.array([1, 1]) / np.sqrt(2)) == pytest.approx(1.0)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
@pytest.mark.parametrize("branch", common.BRANCHES)
def test_frameworks_agree(fw, branch):
    a = load("qiskit_impl.py").run_branch(ANGLES[0], branch, "generic")[1]
    b = load(f"{fw}_impl.py").run_branch(ANGLES[0], branch, "generic")[1]
    assert common.state_fidelity(a, b) == pytest.approx(1.0)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("angles", ANGLES)
def test_bug_hidden_when_first_outcome_is_zero(bug, angles):
    f = fids(bug, angles, "generic")
    assert all(f[b] == pytest.approx(1.0, abs=1e-9) for b in common.BRANCHES if b[0] == 0)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("angles", TRIVIAL)
def test_bug_hidden_when_theta2_is_0_or_pi(bug, angles):
    assert min(fids(bug, angles, "generic").values()) == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("name", GRAPHS)
def test_bug_hidden_in_graph_states(bug, name):
    assert np.allclose(load(bug).stabilizer_values(name), 1.0)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_branch_probabilities(bug):
    assert np.allclose([load(bug).run_branch(ANGLES[0], b, "generic")[0] for b in common.BRANCHES], 1 / 8)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("angles", GENERIC)
def test_bug_caught_when_first_outcome_is_one(bug, angles):
    f = fids(bug, angles, "generic")
    assert all(f[b] < 0.9 for b in common.BRANCHES if b[0] == 1)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_average_fidelity(bug):
    assert np.mean(list(fids(bug, ANGLES[0], "generic").values())) < 0.95
