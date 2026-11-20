"""L7-14 Quantum Volume (Cirq). Same model circuits and pass rule as qiskit_impl.py;
two-qubit unitaries as cirq.MatrixGate. (cirq.contrib.quantum_volume exists; not used here.)"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SIM = cirq.Simulator(dtype=np.complex128)


def model_circuit(n: int, seed: int) -> cirq.Circuit:
    q = cirq.LineQubit.range(n)
    ops = []
    for perm, unitaries in common.model(n, seed):
        for k, u in enumerate(unitaries):
            a, b = perm[2 * k], perm[2 * k + 1]                    # pair from the random permutation
            ops.append(cirq.MatrixGate(u).on(q[a], q[b]))
    return cirq.Circuit(ops)


def ideal_probs(n: int, seed: int) -> np.ndarray:
    q = cirq.LineQubit.range(n)
    circuit = model_circuit(n, seed)
    circuit += cirq.I.on_each(*q)                                   # make sure every qubit is present
    return np.abs(SIM.simulate(circuit, qubit_order=q).final_state_vector) ** 2


def hops(n: int, lam=common.LAM) -> list:
    out = []
    for s in range(common.CIRCUITS):
        p = ideal_probs(n, s)
        out.append(common.hop(common.noisy_probs(p, n, lam), p))
    return out


def report(lam=common.LAM) -> dict:
    res = {n: common.passes(hops(n, lam)) for n in common.WIDTHS}
    return {"widths": res, "QV": common.quantum_volume({n: r[2] for n, r in res.items()})}


if __name__ == "__main__":
    r = report()
    for n, (mean, se, ok) in r["widths"].items():
        print(f"width {n}: HOP {mean:.3f} +- {2 * se:.3f} -> {'pass' if ok else 'fail'}")
    print("Quantum Volume:", r["QV"])
