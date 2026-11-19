"""L7-10 shared data: a Bell circuit run once on a real IBM QPU, and checks on the saved counts.

hardware_counts.json is written by run_on_ibm.py (one real run) and is read by every framework, so the
tests never need an IBM account. Bitstrings are q0-first.
"""
import json
from pathlib import Path

SHOTS = 1024
IDEAL = {"00": 0.5, "01": 0.0, "10": 0.0, "11": 0.5}
HARDWARE_FILE = Path(__file__).parent / "hardware_counts.json"


def load_hardware():
    """Return the saved run as a dict, or None if run_on_ibm.py has not been run yet."""
    if not HARDWARE_FILE.exists():
        return None
    return json.loads(HARDWARE_FILE.read_text())


def probs_from_counts(counts: dict) -> dict:
    total = sum(counts.values())
    return {b: counts.get(b, 0) / total for b in IDEAL}


def tvd(p: dict, q: dict) -> float:
    """Total variation distance: 0 for identical distributions, 1 for disjoint ones."""
    return 0.5 * sum(abs(p.get(b, 0.0) - q.get(b, 0.0)) for b in IDEAL)
