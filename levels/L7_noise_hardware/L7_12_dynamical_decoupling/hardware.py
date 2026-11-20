"""L7-12 on real hardware: an idle Bell pair, with and without CPMG-2 dynamical decoupling.

Real delays of up to 200 us. DD adds X X at t/4 and 3t/4 (the same sequence as the simulation). DD only
cancels SLOW noise (frequency drifts, crosstalk with neighbouring qubits). T1 decay and fast noise remain,
so on a real device DD may help a lot, a little, or not at all: this run measures which. The tests only
check what must hold (idling hurts, the pulses reached the device); the README reports the actual gain.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

from qiskit import QuantumCircuit

SHOTS = 1024
SAME_LAYOUT = True
SCHEDULING = "alap"
HW_TIMES = (0, 25, 50, 100, 200)                   # microseconds


def idle(t: float, dd: bool) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    if t:
        segs = [t / 4, t / 2, t / 4] if dd else [t]
        for k, s in enumerate(segs):
            qc.delay(s, [0, 1], unit="us")
            if k < len(segs) - 1:
                qc.x([0, 1])
    qc.cx(0, 1)
    qc.h(0)
    qc.measure_all()
    return qc


def circuits() -> dict:
    return {f"{'dd' if dd else 'free'}_{t}": idle(t, dd) for dd in (False, True) for t in HW_TIMES}


def analyse(run: dict) -> dict:
    free = {t: hw.prob(hw.counts(run, f"free_{t}"), "00") for t in HW_TIMES}
    dd = {t: hw.prob(hw.counts(run, f"dd_{t}"), "00") for t in HW_TIMES}
    return {"physical qubits": run["circuits"]["free_0"]["physical_qubits"], "fidelity without DD": free,
            "fidelity with DD": dd, "gain at longest wait": dd[HW_TIMES[-1]] - free[HW_TIMES[-1]]}


if __name__ == "__main__":
    hw.show(__file__, analyse)
