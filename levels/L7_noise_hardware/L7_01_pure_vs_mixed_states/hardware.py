"""L7-01 on real hardware: measure one qubit in the X, Y and Z bases (state tomography) and rebuild rho.

rho = (I + rx X + ry Y + rz Z) / 2 with r = (<X>, <Y>, <Z>), so purity = (1 + |r|^2) / 2.
    pure      RY(theta) P(phi) on q0
    reduced   RY(theta) q0, CNOT q0 -> q1, measure only q0 (q0 alone is mixed when entangled)
    mixture   |0> and |1> prepared in separate runs and combined 50/50 (a classical coin)
Device noise makes "pure" states slightly mixed.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit

SHOTS = 4096
common = hw.sibling(__file__, "common")
BASES = ("x", "y", "z")


def rotate_and_measure(qc: QuantumCircuit, basis: str) -> QuantumCircuit:
    if basis == "x":
        qc.h(0)
    elif basis == "y":
        qc.sdg(0)
        qc.h(0)
    qc.add_register(ClassicalRegister(1, "m"))
    qc.measure(0, 0)
    return qc


def circuits() -> dict:
    out = {}
    for i, (theta, phi) in enumerate(common.PURE_CASES):
        for b in BASES:
            qc = QuantumCircuit(1)
            qc.ry(theta, 0)
            qc.p(phi, 0)
            out[f"pure{i}_{b}"] = rotate_and_measure(qc, b)
    for i, theta in enumerate(common.REDUCED_THETAS):
        for b in BASES:
            qc = QuantumCircuit(2)
            qc.ry(theta, 0)
            qc.cx(0, 1)
            out[f"reduced{i}_{b}"] = rotate_and_measure(qc, b)
    return out


def bloch(run, prefix) -> np.ndarray:
    return hw.bloch_from_basis_counts(*(hw.counts(run, f"{prefix}_{b}") for b in BASES))


def rho_from_bloch(r) -> np.ndarray:
    return (np.eye(2) + r[0] * common.X + r[1] * common.Y + r[2] * common.Z) / 2


def analyse(run: dict) -> dict:
    out = {}
    for i, case in enumerate(common.PURE_CASES):
        r = bloch(run, f"pure{i}")
        out[f"pure{i}"] = {"bloch": r.round(3).tolist(), "ideal": common.bloch(common.classical_pure(*case)).round(3).tolist(),
                           "purity": float((1 + r @ r) / 2)}
    for i, theta in enumerate(common.REDUCED_THETAS):
        r = bloch(run, f"reduced{i}")
        out[f"reduced{i}"] = {"bloch": r.round(3).tolist(), "ideal": common.bloch(common.classical_reduced(theta)).round(3).tolist(),
                              "purity": float((1 + r @ r) / 2), "ideal purity": common.purity(common.classical_reduced(theta))}
    r_mix = 0.5 * bloch(run, "pure0") + 0.5 * bloch(run, "pure3")            # |0> and |1>, 50/50
    out["mixture |0>,|1>"] = {"bloch": r_mix.round(3).tolist(), "purity": float((1 + r_mix @ r_mix) / 2),
                              "entropy": common.entropy(rho_from_bloch(r_mix))}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)
