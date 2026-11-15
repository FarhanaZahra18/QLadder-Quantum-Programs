"""L6-08 Excited states with VQD (Qiskit).

VQE (L6-04) only finds the ground state. Variational quantum deflation finds the next levels one by one:
level k minimises  <H> + BETA * sum_j |<psi_j|psi>|^2  over the states psi_j already found.
Each overlap is a statevector inner product here (on hardware: a swap test or compute-uncompute circuit).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = SparsePauliOp.from_list([(p[::-1], c) for c, p in common.TERMS])


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    for layer in range(common.LAYERS):
        qc.cx(0, 1)
        qc.ry(t[2 + 2 * layer], 0)
        qc.ry(t[3 + 2 * layer], 1)
    return qc


def build_circuit(t=common.STARTS[0]) -> QuantumCircuit:
    return ansatz(t)


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def energy(t) -> float:
    return float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(H)))


def penalty(s, previous) -> float:
    return common.BETA * sum(abs(np.vdot(p, s)) ** 2 for p in previous)


def cost(t, previous) -> float:
    sv = Statevector.from_instruction(ansatz(t))
    return float(np.real(sv.expectation_value(H))) + penalty(sv.reverse_qargs().data, previous)


def run_vqd(levels: int = 3):
    """Returns (energies, states) for levels 0, 1, ..."""
    energies, states = [], []
    for k in range(levels):
        t = common.minimise(lambda x: cost(x, states), common.STARTS[k])
        energies.append(energy(t))
        states.append(state(t))
    return energies, states


if __name__ == "__main__":
    print(ansatz(common.STARTS[0]).draw())
    exact = common.eigenvalues()
    energies, states = run_vqd()
    print("level | VQD energy | exact    | max overlap with lower levels")
    for k, (e, s) in enumerate(zip(energies, states)):
        ov = max([abs(np.vdot(p, s)) ** 2 for p in states[:k]], default=0.0)
        print(f"  {k}   | {e:+.5f}   | {exact[k]:+.5f} | {ov:.2e}")
    print("exact spectrum:", np.round(exact, 5))
