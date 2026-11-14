"""L1-09 Interference: H, phase, H (Qiskit).

H splits |0> into two paths (|0> and |1>). A phase gate P(phi) shifts the |1> path.
The second H recombines the paths, and they add up or cancel depending on phi:
    P(1) = sin^2(phi / 2)
phi = 0  -> paths cancel on |1>: always 0   (H then H does nothing!)
phi = pi -> paths cancel on |0>: always 1
This is how hidden phases (L1-07) become visible in measurements.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(phi: float = 0.0) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)         # split
    qc.p(phi, 0)    # phase on the |1> path
    qc.h(0)         # recombine -> interference
    return qc


def p1(phi: float) -> float:
    return float(np.abs(Statevector.from_instruction(build_circuit(phi)).data[1]) ** 2)


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(phi)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    print(build_circuit(np.pi / 2).draw())
    for name, phi in [("0 (H H)", 0), ("pi/2 (S)", np.pi / 2), ("pi (Z)", np.pi)]:
        print(f"phi = {name:<9}  P(1) = {p1(phi):.3f}   counts: {sample(phi)}")
