"""L10-05 Bit-ordering bug (Cirq).

Cirq writes measurement bits in the order the qubits are passed to cirq.measure and orders state vector indices
with the first qubit of qubit_order as the most significant bit; with q0, q1 in that order this is q0 first:
to_q0_first does nothing.
"""
import importlib.util
from collections import Counter
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l10_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
ONE = {"x": cirq.X, "h": cirq.H}


def to_q0_first(native_key: str) -> str:
    return native_key                                             # Cirq: measured in the order q0, q1


def build_circuit(name="asymmetric") -> cirq.Circuit:
    ops = []
    for op in common.STATES[name]:
        if op[0] in ONE:
            ops.append(ONE[op[0]](Q[op[1]]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        else:
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
    return cirq.Circuit(ops)


def native_counts(name, shots=common.SHOTS, seed=common.SEED) -> dict:
    c = build_circuit(name) + cirq.measure(*Q, key="m")
    bits = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    return dict(Counter("".join(str(b) for b in row) for row in bits))


def native_state(name) -> np.ndarray:
    c = cirq.Circuit(cirq.I.on_each(*Q)) + build_circuit(name)
    return cirq.Simulator(dtype=np.complex128).simulate(c, qubit_order=Q).final_state_vector


def counts_q0_first(name) -> dict:
    return {to_q0_first(k): v for k, v in native_counts(name).items()}


def state_probs_q0_first(name) -> dict:
    p = np.abs(native_state(name)) ** 2
    return {to_q0_first(format(i, "02b")): float(pi) for i, pi in enumerate(p) if pi > 1e-12}


if __name__ == "__main__":
    for name in common.STATES:
        m = common.marginals(common.normalise(counts_q0_first(name)))
        print(f"{name:<11} native {str(dict(sorted(native_counts(name).items()))):<26} P(q0=1) {m[0]:.3f}  P(q1=1) {m[1]:.3f}")
