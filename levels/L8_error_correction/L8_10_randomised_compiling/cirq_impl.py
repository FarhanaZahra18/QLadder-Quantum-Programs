"""L8-10 Randomised compiling / Pauli twirling (Cirq).

Same circuit, coherent error, frame propagation and averaging as qiskit_impl.py; states from cirq.Simulator.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
GATE = {1: cirq.X, 2: cirq.Y, 3: cirq.Z}


def propagate(a: int, b: int):
    """(P_a on control, P_b on target) -> the pair after the CNOT, via (x, z) bits: X_c -> X_c X_t, Z_t -> Z_c Z_t."""
    xc, zc = a in (1, 2), a in (2, 3)
    xt, zt = b in (1, 2), b in (2, 3)
    xt, zc = xt ^ xc, zc ^ zt
    code = lambda x, z: {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}[(int(x), int(z))]
    return code(xc, zc), code(xt, zt)


def _pauli(a, b):
    return ([GATE[a](Q[0])] if a else []) + ([GATE[b](Q[1])] if b else [])


def build_circuit(layers=2, frames=None, eps=common.EPS) -> cirq.Circuit:
    ops = [cirq.ry(common.THETAS[0]).on(Q[0]), cirq.ry(common.THETAS[1]).on(Q[1])]
    for k in range(layers):
        if frames:
            ops += _pauli(*frames[k])
        ops.append(cirq.CNOT(Q[0], Q[1]))
        if eps:
            ops.append(cirq.rx(eps).on(Q[1]))                     # coherent error of this CNOT
        if frames:
            ops += _pauli(*propagate(*frames[k]))
    return cirq.Circuit(ops)


def state(layers, frames=None, eps=common.EPS) -> np.ndarray:
    return SIM.simulate(build_circuit(layers, frames, eps), qubit_order=Q).final_state_vector   # q0 leftmost


def infidelity(layers, frame_list=None, eps=common.EPS) -> float:
    """frame_list None: coherent (no twirl). Otherwise the average over the listed frame sequences."""
    psi = common.ideal_state(layers)
    states = [state(layers, None, eps)] if frame_list is None else [state(layers, f, eps) for f in frame_list]
    return 1 - common.fidelity_of_average(psi, states)


def twirled(layers, eps=common.EPS) -> float:
    return infidelity(layers, common.sample_frames(layers), eps)


if __name__ == "__main__":
    for L in common.LAYERS:
        print(f"layers {L}: coherent {infidelity(L):.5f}   twirled {twirled(L):.5f}")
    print("all 256 frames for 2 layers:", round(infidelity(2, common.all_frames(2)), 6))
