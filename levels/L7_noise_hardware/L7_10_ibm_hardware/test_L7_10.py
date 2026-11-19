"""Tests for L7-10. Run from the repo root:  pytest  (q0-first; no IBM account needed)

The hardware tests read hardware_counts.json and are skipped until run_on_ibm.py has been run once.
"""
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
BUGS = [f"buggy/{fw}_buggy_missing_cnot.py" for fw in FWS]
RUN = common.load_hardware()
needs_run = pytest.mark.skipif(RUN is None, reason="hardware_counts.json not saved yet (run run_on_ibm.py once)")


@pytest.mark.parametrize("impl", IMPLS)
def test_ideal_bell_distribution(impl):
    p = load(impl).ideal_probs()
    for b in common.IDEAL:
        assert p[b] == pytest.approx(common.IDEAL[b], abs=1e-12)


def test_tvd_itself():
    assert common.tvd(common.IDEAL, common.IDEAL) == 0
    assert common.tvd(common.IDEAL, {"01": 0.5, "10": 0.5}) == pytest.approx(1.0)      # control: disjoint


@needs_run
def test_saved_run_is_complete():
    assert RUN["backend"].startswith("ibm_")
    assert RUN["shots"] == common.SHOTS == sum(RUN["counts"].values())
    assert set(RUN["counts"]) <= set(common.IDEAL)
    assert RUN["job_id"]


@needs_run
def test_hardware_close_to_ideal():
    p = common.probs_from_counts(RUN["counts"])
    assert p["00"] + p["11"] > 0.85                      # mostly correlated outcomes
    assert abs(p["00"] - p["11"]) < 0.1
    assert common.tvd(p, common.IDEAL) < 0.15


@needs_run
def test_hardware_is_noisy():
    # control: a real device gives some 01 and 10. Exactly 0 would suggest a simulator was saved instead.
    p = common.probs_from_counts(RUN["counts"])
    assert p["01"] + p["10"] > 0


@pytest.mark.parametrize("bug", BUGS)
def test_bug_hidden_by_single_outcome_check(bug):
    assert load(bug).ideal_probs()["00"] == pytest.approx(0.5)


@pytest.mark.parametrize("bug", BUGS)
def test_bug_caught_by_full_distribution(bug):
    p = load(bug).ideal_probs()
    assert p["11"] == pytest.approx(0.0, abs=1e-12)
    assert common.tvd(p, common.IDEAL) == pytest.approx(0.5)


@needs_run
@pytest.mark.parametrize("bug", BUGS)
def test_bug_disagrees_with_hardware(bug):
    assert common.tvd(load(bug).ideal_probs(), common.probs_from_counts(RUN["counts"])) > 0.3
