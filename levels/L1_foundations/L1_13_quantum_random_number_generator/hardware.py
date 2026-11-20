"""L1-13 on real hardware: 3 qubits in superposition, 4096 shots of truly quantum random bits.

On a simulator the "randomness" comes from a seeded classical generator. Here it comes from measurement.
Real devices are slightly biased (|1> is read as 0 a bit more often), so the check is "close to fair".
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

from qiskit import QuantumCircuit

SHOTS = 4096
N = 3


def circuits() -> dict:
    qc = QuantumCircuit(N)
    qc.h(range(N))
    qc.measure_all()
    return {"random_bits": qc}


def dice(counts: dict) -> dict:
    """Rejection sampling on the 3-bit values: keep 0-5 as dice 1-6, drop 6 and 7 (as in qiskit_impl)."""
    kept = {str(int(k, 2) + 1): v for k, v in counts.items() if int(k, 2) < 6}
    total = sum(kept.values())
    return {face: kept.get(face, 0) / total for face in "123456"}


def analyse(run: dict) -> dict:
    c = hw.counts(run, "random_bits")
    p = hw.probs(c)
    p_one = {f"q{i}": 1 - hw.prob(hw.marginal(c, [i]), "0") for i in range(N)}
    return {"outcomes": {k: p.get(k, 0.0) for k in sorted(p)}, "P(1) per qubit": p_one,
            "max outcome deviation from 1/8": max(abs(p.get(format(k, "03b"), 0.0) - 1 / 8) for k in range(8)),
            "dice": dice(c)}


if __name__ == "__main__":
    hw.show(__file__, analyse)
