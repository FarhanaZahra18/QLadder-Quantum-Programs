"""L7-13 BUGGY (cirq): bit_order_reversed.

The ideal probabilities are listed with the qubit order reversed (q3 first). Scoring the program's own
simulated samples against them still gives a perfect XEB, because both use the same wrong order. Real
measured counts (or another framework) disagree.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N_QUBITS)
SIM = cirq.Simulator(dtype=np.complex128)


def random_circuit(depth: int, seed: int) -> cirq.Circuit:
    ops = []
    for c, layer in enumerate(common.random_layers(depth, seed)):
        ops += [cirq.MatrixGate(common.GATES[g]).on(Q[q]) for q, g in enumerate(layer)]
        if c < depth:
            ops += [cirq.CZ(Q[a], Q[b]) for a, b in common.cz_pairs(c)]
    return cirq.Circuit(ops)


def ideal_probs(depth: int, seed: int) -> np.ndarray:
    psi = SIM.simulate(random_circuit(depth, seed), qubit_order=Q[::-1]).final_state_vector   # BUG: bit order reversed
    return np.abs(psi) ** 2


def xeb_curve(lam=common.LAM, shots=None) -> dict:
    out = {}
    for d in common.DEPTHS:
        vals = []
        for s in range(common.CIRCUITS_PER_DEPTH):
            p = ideal_probs(d, s)
            q = common.noisy_probs(p, d, lam)
            if shots:
                q = common.sample(q, shots, seed=10 * d + s)
            vals.append(common.xeb(q, p))
        out[d] = float(np.mean(vals))
    return out

