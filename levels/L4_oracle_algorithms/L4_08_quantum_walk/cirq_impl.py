"""L4-08 Discrete-time quantum walk on a cycle of 16 sites (Cirq).
Qubit 0 = coin, qubits 1-4 = position (qubit 1 most significant). Same walk as qiskit_impl.py.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
NP = common.N_POS
Q = cirq.LineQubit.range(NP + 1)
POS = Q[1:]


def shift():
    inc = [cirq.X(POS[j]).controlled_by(Q[0], *POS[j + 1:]) for j in range(NP)]
    return inc + [cirq.X(Q[0])] + inc[::-1] + [cirq.X(Q[0])]


def build_circuit(steps: int = 3) -> cirq.Circuit:
    ops = [cirq.X(POS[0]), cirq.H(Q[0]), cirq.S(Q[0])]
    for _ in range(steps):
        ops += [cirq.H(Q[0])]                    # coin toss every step
        ops += shift()
    return cirq.Circuit(ops)


def position_probs(steps: int) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(steps), qubit_order=Q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2, common.SITES).sum(axis=0)   # sum out the coin (leftmost bit)


if __name__ == "__main__":
    print("t | spread quantum | spread classical | P(back at start) quantum vs classical")
    for t in range(8):
        p, c = position_probs(t), common.classical_probs(t)
        print(f"{t} |     {common.spread(p):.3f}      |      {common.spread(c):.3f}       | {p[common.START]:.3f} vs {c[common.START]:.3f}")
