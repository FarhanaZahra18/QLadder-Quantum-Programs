"""L7-02 on real hardware: Pauli noise channels built from real runs.

A bit flip with probability p means: with prob. 1 - p nothing happens, with prob. p an X happens. So run the
state with I, X, Y and Z applied (tomography in 3 bases each) and mix the results with the channel's
weights. Expected: each Bloch component shrinks as in common.SHRINK, on top of the device's own noise.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit

SHOTS = 4096
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")
THETA, PHI, P = 1.1, 0.7, 0.25
PAULIS = ("i", "x", "y", "z")
BASES = ("x", "y", "z")
WEIGHTS = {"bit_flip": {"i": 1 - P, "x": P}, "phase_flip": {"i": 1 - P, "z": P},
           "depolarising": {"i": 1 - P, "x": P / 3, "y": P / 3, "z": P / 3}}


def circuits() -> dict:
    out = {}
    for pauli in PAULIS:
        for b in BASES:
            qc = QuantumCircuit(1)
            qc.ry(THETA, 0)
            qc.p(PHI, 0)
            if pauli != "i":
                getattr(qc, pauli)(0)
            if b == "x":
                qc.h(0)
            elif b == "y":
                qc.sdg(0)
                qc.h(0)
            qc.add_register(ClassicalRegister(1, "m"))
            qc.measure(0, 0)
            out[f"{pauli}_{b}"] = qc
    return out


def bloch(run, pauli) -> np.ndarray:
    return hw.bloch_from_basis_counts(*(hw.counts(run, f"{pauli}_{b}") for b in BASES))


def analyse(run: dict) -> dict:
    before = bloch(run, "i")
    out = {"before": {"bloch": before.round(3).tolist(),
                      "ideal": common.bloch(common.STATES["generic"]).round(3).tolist()}}
    for name, w in WEIGHTS.items():
        after = sum(wt * bloch(run, pauli) for pauli, wt in w.items())
        out[name] = {"bloch": after.round(3).tolist(), "model": (common.SHRINK[name](P) * before).round(3).tolist()}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)
