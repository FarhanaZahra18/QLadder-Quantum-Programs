"""L8-07 on real hardware: zero-noise extrapolation of <Z0 Z1> on two real qubits.

The program is repeated 12 times (12 CNOTs, ideal <Z0 Z1> = -0.904) so the device noise is clearly visible.
Folded circuits for lambda = 1, 3, 5 (barriers and optimization level 0 keep the compiler from cancelling
G G^dagger G), each run twice. Also run: the buggy folding (CNOTs only), to see how much it matters on a
device whose one-qubit gates are about 10 times better than its two-qubit gates.
Readout error is not scaled by folding, so ZNE cannot remove it (that is L8-08's job).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np
from qiskit import QuantumCircuit

SHOTS = 4096
OPTIMIZATION_LEVEL = 0
HW_LAYERS = 12
REPEATS = 2
common = hw.sibling(__file__, "common")
OPS = [op for _ in range(HW_LAYERS) for op in (("ry", 0.4, 0), ("ry", 0.7, 1), ("cx", 0, 1))]


def fold(ops, scale, cnots_only=False) -> list:
    k = (scale - 1) // 2
    out = []
    for op in ops:
        out.append(op)
        if not cnots_only or op[0] == "cx":
            out += [common.inverse(op), op] * k
    return out


def to_circuit(ops) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in ops:
        if op[0] == "ry":
            qc.ry(op[1], op[2])
        else:
            qc.cx(op[1], op[2])
        qc.barrier()
    qc.measure_all()
    return qc


def circuits() -> dict:
    out = {}
    for kind, only in (("fold", False), ("cxfold", True)):
        for s in common.SCALES:
            for r in range(REPEATS):
                out[f"{kind}_s{s}_r{r}"] = to_circuit(fold(OPS, s, only))
    return out


def ideal() -> float:
    p = hw.ideal_probs(to_circuit(OPS))
    return sum(v * (-1) ** (int(k[0]) + int(k[1])) for k, v in p.items())


def analyse(run: dict) -> dict:
    out = {"ideal": ideal()}
    for kind in ("fold", "cxfold"):
        vals = [float(np.mean([hw.expect_z(hw.counts(run, f"{kind}_s{s}_r{r}"), [0, 1]) for r in range(REPEATS)]))
                for s in common.SCALES]
        out[kind] = {"values": dict(zip(common.SCALES, vals)), "linear": common.linear(common.SCALES, vals),
                     "richardson": common.richardson(common.SCALES, vals)}
    out["physical qubits"] = run["circuits"]["fold_s1_r0"]["physical_qubits"]
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)
