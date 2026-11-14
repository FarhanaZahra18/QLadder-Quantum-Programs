"""L1-12 Measuring in the X and Y bases (Qiskit).

Hardware only measures in the Z basis (|0> / |1>). To measure along X or Y,
rotate that axis onto Z first, then measure:
    Z basis: nothing        ("0" = |0>,  "1" = |1>)
    X basis: H              ("0" = |+>,  "1" = |->)
    Y basis: S-dagger, H    ("0" = |+i>, "1" = |-i>)
Now |+> and |-> (identical in Z-basis counts) give different, certain results.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["x", "h"], "+i": ["h", "s"], "-i": ["h", "sdg"]}
BASIS_CHANGE = {"Z": [], "X": ["h"], "Y": ["sdg", "h"]}


def build_circuit(state: str = "+", basis: str = "X") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for g in PREP[state]:
        getattr(qc, g)(0)
    qc.barrier()                    # preparation | measurement basis
    for g in BASIS_CHANGE[basis]:
        getattr(qc, g)(0)           # rotate the chosen axis onto Z
    return qc


def p0(state: str, basis: str) -> float:
    """Exact probability of outcome "0" (the + direction of that axis)."""
    return float(abs(Statevector.from_instruction(build_circuit(state, basis)).data[0]) ** 2)


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(state, basis)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    print(build_circuit("+i", "Y").draw())
    print("P(outcome 0)    Z-basis  X-basis  Y-basis")
    for s in PREP:
        print(f"  |{s:<2}>         " + "  ".join(f"{p0(s, b):>7.2f}" for b in "ZXY"))
    print("\n|+> vs |-> in Z basis:", measure("+", "Z"), measure("-", "Z"), " (look the same)")
    print("|+> vs |-> in X basis:", measure("+", "X"), measure("-", "X"), " (clearly different)")
