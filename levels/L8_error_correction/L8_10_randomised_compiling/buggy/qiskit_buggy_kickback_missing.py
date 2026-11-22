"""L8-10 BUGGY (qiskit): kickback_missing.

The frame after the CNOT is propagated without phase kickback: Z on the target stays Z_t instead of becoming
Z_c Z_t. For the 8 frames with Z or Y on the target the "twirled" circuit is no longer the CNOT.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
GATE = {1: "x", 2: "y", 3: "z"}


def propagate(a: int, b: int):
    """(P_a on control, P_b on target) -> the pair after the CNOT, via (x, z) bits: X_c -> X_c X_t, Z_t -> Z_c Z_t."""
    xc, zc = a in (1, 2), a in (2, 3)
    xt, zt = b in (1, 2), b in (2, 3)
    xt, zc = xt ^ xc, zc                                          # BUG: Z_t should also flip Z on the control
    code = lambda x, z: {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}[(int(x), int(z))]
    return code(xc, zc), code(xt, zt)


def _pauli(qc, a, b):
    if a:
        getattr(qc, GATE[a])(0)
    if b:
        getattr(qc, GATE[b])(1)


def build_circuit(layers=2, frames=None, eps=common.EPS) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(common.THETAS[0], 0)
    qc.ry(common.THETAS[1], 1)
    for k in range(layers):
        if frames:
            _pauli(qc, *frames[k])
        qc.cx(0, 1)
        if eps:
            qc.rx(eps, 1)                                         # coherent error of this CNOT
        if frames:
            _pauli(qc, *propagate(*frames[k]))
    return qc


def state(layers, frames=None, eps=common.EPS) -> np.ndarray:
    return Statevector(build_circuit(layers, frames, eps).reverse_bits()).data   # q0-first


def infidelity(layers, frame_list=None, eps=common.EPS) -> float:
    """frame_list None: coherent (no twirl). Otherwise the average over the listed frame sequences."""
    psi = common.ideal_state(layers)
    states = [state(layers, None, eps)] if frame_list is None else [state(layers, f, eps) for f in frame_list]
    return 1 - common.fidelity_of_average(psi, states)


def twirled(layers, eps=common.EPS) -> float:
    return infidelity(layers, common.sample_frames(layers), eps)
