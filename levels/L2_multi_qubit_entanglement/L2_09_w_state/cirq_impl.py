"""L2-09 W state (Cirq).  (|100> + |010> + |001>)/sqrt(3)

Controlled rotation: cirq.ry(angle).controlled().on(control, target).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(3)
THETA = 2 * np.arccos(np.sqrt(2 / 3))


def build_circuit() -> cirq.Circuit:
    a, b, c = Q
    return cirq.Circuit(
        cirq.ry(THETA)(a),
        cirq.X(a), cirq.ry(np.pi / 2).controlled().on(a, b), cirq.X(a),
        cirq.X(c), cirq.CNOT(a, c), cirq.CNOT(b, c),
    )


def statevector() -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(), qubit_order=Q).final_state_vector


def sample(shots: int = 3000, seed: int | None = 42) -> dict[str, int]:
    c = build_circuit() + cirq.measure(*Q, key="m")
    hist = cirq.Simulator(seed=seed).run(c, repetitions=shots).histogram(key="m")
    return {format(k, "03b"): v for k, v in hist.items()}


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit())
    print("Statevector:", statevector())
    print("Counts:", sample(), "  <- 100, 010, 001, each ~1/3")
    print("Lose qubit 2 (reads 0): concurrence of the rest =",
          round(common.concurrence_after_last_qubit_reads_0(statevector()), 3), "  (GHZ would give 0)")
