"""L7-13 Random circuits and XEB (Cirq). Same circuits and scoring as qiskit_impl.py,
single-qubit gates as cirq.MatrixGate. (cirq.experiments has a full XEB toolkit, not used here.)"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_13_common", Path(__file__).parent / "common.py")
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
    psi = SIM.simulate(random_circuit(depth, seed), qubit_order=Q).final_state_vector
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


if __name__ == "__main__":
    c = random_circuit(2, 0)
    print("depth-2 circuit:", len(list(c.all_operations())), "operations,", len(c), "moments")
    exact = xeb_curve()
    for d in common.DEPTHS:
        print(f"depth {d:2}: XEB {exact[d]:.4f}  (expected {(1 - common.LAM) ** d:.4f})")
