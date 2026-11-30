"""L10-05 Bit-ordering bug (PennyLane).

PennyLane writes bitstrings with wire 0 on the left and orders state vector indices with wire 0 as the most
significant bit, which is already q0 first: to_q0_first does nothing.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ONE = {"x": qml.PauliX, "h": qml.Hadamard}


def to_q0_first(native_key: str) -> str:
    return native_key                                             # PennyLane: wire 0 is already leftmost


def _program(name):
    for op in common.STATES[name]:
        if op[0] in ONE:
            ONE[op[0]](wires=op[1])
        elif op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        else:
            qml.CNOT(wires=[op[1], op[2]])


@qml.qnode(qml.device("default.qubit", wires=2))
def _state(name):
    _program(name)
    return qml.state()


def native_counts(name, shots=common.SHOTS, seed=common.SEED) -> dict:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def run():
        _program(name)
        return qml.counts(wires=[0, 1])
    return {str(k): int(v) for k, v in run().items()}


def native_state(name) -> np.ndarray:
    return np.asarray(_state(name))                                # index high bit = wire 0


def counts_q0_first(name) -> dict:
    return {to_q0_first(k): v for k, v in native_counts(name).items()}


def state_probs_q0_first(name) -> dict:
    p = np.abs(native_state(name)) ** 2
    return {to_q0_first(format(i, "02b")): float(pi) for i, pi in enumerate(p) if pi > 1e-12}


if __name__ == "__main__":
    for name in common.STATES:
        m = common.marginals(common.normalise(counts_q0_first(name)))
        print(f"{name:<11} native {str(dict(sorted(native_counts(name).items()))):<26} P(q0=1) {m[0]:.3f}  P(q1=1) {m[1]:.3f}")
