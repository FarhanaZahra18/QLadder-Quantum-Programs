"""Tests for L8-10. Run from the repo root:  pytest"""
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
BUGS = [f"buggy/{fw}_buggy_kickback_missing.py" for fw in FWS]
L = common.LAYERS
SAFE = [f for f in common.FRAMES if f[1] in (0, 1)]               # I or X on the target


@lru_cache(maxsize=None)
def twirled(path, layers, eps=common.EPS):
    return load(path).twirled(layers, eps)


@lru_cache(maxsize=None)
def exhaustive(path, layers, eps=common.EPS):
    return load(path).infidelity(layers, common.all_frames(layers), eps)


def _same_up_to_phase(a, b):
    k = np.flatnonzero(np.abs(b) > 1e-9)[0]
    return np.allclose(a, (a.flat[k] / b.flat[k]) * b)


# --- model ---------------------------------------------------------------------------------------------
def test_flip_probability():
    assert common.flip_probability(0.15) == pytest.approx(np.sin(0.075) ** 2)


@pytest.mark.parametrize("layers", L)
def test_coherent_worse_than_twirled_prediction(layers):
    c, t = common.predicted_infidelity_coherent(layers), common.predicted_infidelity_twirled(layers)
    assert c == pytest.approx(t) if layers == 1 else c > t


def test_coherent_grows_quadratically_twirled_linearly():
    c = [common.predicted_infidelity_coherent(k) for k in (1, 2)]
    t = [common.predicted_infidelity_twirled(k) for k in (1, 2)]
    assert c[1] / c[0] == pytest.approx(4, rel=0.02) and t[1] / t[0] == pytest.approx(2, rel=0.02)


# --- correct implementations ---------------------------------------------------------------------------
@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("frame", common.FRAMES)
def test_propagation_matches_cnot_conjugation(impl, frame):
    c, d = load(impl).propagate(*frame)
    assert _same_up_to_phase(common.CNOT @ common.pauli2(*frame) @ common.CNOT, common.pauli2(c, d))


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("frame", common.FRAMES)
def test_every_frame_is_exact_without_error(impl, frame):
    assert load(impl).infidelity(1, [(frame,)], 0.0) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("layers", L)
def test_coherent_matches_prediction(impl, layers):
    assert load(impl).infidelity(layers) == pytest.approx(common.predicted_infidelity_coherent(layers), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("layers", (1, 2))
def test_all_frames_match_pauli_channel_exactly(impl, layers):
    assert exhaustive(impl, layers) == pytest.approx(common.predicted_infidelity_twirled(layers), abs=1e-10)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("layers", (4, 8))
def test_sampled_twirl_near_prediction_and_far_below_coherent(impl, layers):
    t = twirled(impl, layers)
    assert t == pytest.approx(common.predicted_infidelity_twirled(layers), rel=0.25)
    assert t < 0.3 * load(impl).infidelity(layers)


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("layers", L)
def test_twirled_without_error_is_exact(impl, layers):
    assert twirled(impl, layers, 0.0) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("fw", ("pennylane", "cirq"))
def test_frameworks_agree(fw):
    frames = common.sample_frames(4)[:20]
    for f in frames:
        a = load("qiskit_impl.py").state(4, f)
        assert _same_up_to_phase(load(f"{fw}_impl.py").state(4, f), a)


# --- buggy variant: what hides it, what catches it -----------------------------------------------------
@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("layers", L)
def test_bug_hidden_untwirled(bug, layers):
    assert load(bug).infidelity(layers) == pytest.approx(common.predicted_infidelity_coherent(layers), abs=1e-10)


@pytest.mark.parametrize("bug", BUGS)
@pytest.mark.parametrize("frame", SAFE)
def test_bug_hidden_for_frames_without_z_on_target(bug, frame):
    assert load(bug).infidelity(1, [(frame,)], 0.0) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_twirl_beats_coherent_at_8_layers(bug):
    assert twirled(bug, 8) < load(bug).infidelity(8)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_without_error(bug):
    assert twirled(bug, 2, 0.0) > 0.05                            # the "identity" twirl damages the state


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_exact_frame_average(bug):
    assert exhaustive(bug, 1) != pytest.approx(common.predicted_infidelity_twirled(1), abs=1e-4)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_conjugation_check(bug):
    c, d = load(bug).propagate(0, 3)                              # Z on the target
    assert not _same_up_to_phase(common.CNOT @ common.pauli2(0, 3) @ common.CNOT, common.pauli2(c, d))
