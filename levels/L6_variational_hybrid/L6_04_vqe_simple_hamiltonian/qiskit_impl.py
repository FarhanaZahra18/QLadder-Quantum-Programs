"""L6-04 VQE for a simple Hamiltonian (Qiskit).

Variational quantum eigensolver for the 2-qubit Heisenberg model H = XX + YY + ZZ:
  1. ansatz |psi(t)> = RY RY . CNOT . RY RY |00>
  2. energy E(t) = <psi(t)|H|psi(t)>  (L6-01)
  3. gradient by parameter shift (L6-02), gradient descent until E stops falling
Compare with the exact ground energy from diagonalising H (-3, the singlet).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = [(0, 1)]


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    for c, tgt in ENTANGLERS:
        qc.cx(c, tgt)
    qc.ry(t[2], 0)
    qc.ry(t[3], 1)
    return qc


def build_circuit(t=common.START) -> QuantumCircuit:
    return ansatz(t)


def _op(terms) -> SparsePauliOp:
    return SparsePauliOp.from_list([(label[::-1], c) for c, label in terms])


def energy_fn(terms=common.HEISENBERG):
    op = _op(terms)
    return lambda t: float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(op)))


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))


if __name__ == "__main__":
    print(ansatz(common.START).draw())
    for name, terms in (("Heisenberg XX+YY+ZZ", common.HEISENBERG), ("product Z0+Z1+0.5X0", common.PRODUCT)):
        t, h = run_vqe(terms)
        fid = abs(np.vdot(common.ground_state(terms), state(t))) ** 2
        print(f"{name}: E after steps 0/10/50/100 = " + ", ".join(f"{h[i]:+.4f}" for i in (0, 10, 50, 100))
              + f" | exact E0 = {common.ground_energy(terms):+.4f} | fidelity with ground state {fid:.6f}")
    t, _ = run_vqe()
    print("Heisenberg VQE state (q0 first):", np.round(state(t).real, 4), " singlet = (|01> - |10>)/sqrt(2)")
