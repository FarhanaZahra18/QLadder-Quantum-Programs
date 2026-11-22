"""L9-01 Fidelity and trace distance (Cirq).

States from cirq.DensityMatrixSimulator (cirq.depolarize for the noise); F and T as in qiskit_impl.py,
checked against cirq.fidelity.
"""
import importlib.util
import warnings
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def build_circuit(name="noisy_bell") -> cirq.Circuit:
    ops = []
    for op in common.STATES[name]:
        if op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        elif op[0] == "h":
            ops.append(cirq.H(Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        else:
            ops.append(cirq.depolarize(op[1]).on(Q[op[2]]))
    return cirq.Circuit(ops)


def density_matrix(name: str) -> np.ndarray:
    return SIM.simulate(build_circuit(name), qubit_order=Q).final_density_matrix   # q0 leftmost


def fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    s = common.psd_sqrt(rho)
    return float(np.real(np.trace(common.psd_sqrt(s @ sigma @ s))) ** 2)


def library_fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    with warnings.catch_warnings():                                # scipy sqrtm warns on rank-deficient states
        warnings.simplefilter("ignore")
        return float(cirq.fidelity(rho, sigma, qid_shape=(2, 2)))


def compare(a: str, b: str):
    rho, sigma = density_matrix(a), density_matrix(b)
    return fidelity(rho, sigma), common.trace_distance(rho, sigma)


if __name__ == "__main__":
    for a, b in common.PAIRS:
        f, t = compare(a, b)
        print(f"{a + ' vs ' + b:<30} F {f:.5f}   T {t:.5f}")
