"""L6-16 BUGGY (qiskit): jw_z_string_missing.

The Jordan-Wigner creation operator drops its Z string, so the "fermions" no longer anticommute on
different modes (they become hard-core bosons). Number operators n_j and nearest-neighbour hopping on an
open chain do not need the string, so energies of occupation states and the CHAIN spectrum are still right.
Only hopping between modes that are not neighbours (the ring bond 3-0) gets the wrong sign.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_16_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


def jw_creation(j: int) -> dict:
    """a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2."""
    z_string = {}                           # BUG: Jordan-Wigner Z string left out (signs of fermion swaps lost)
    return {common.string({**z_string, j: "X"}): 0.5, common.string({**z_string, j: "Y"}): -0.5j}


def operator(pauli_sum: dict) -> SparsePauliOp:
    return SparsePauliOp.from_list([(label[::-1], c) for label, c in pauli_sum.items()]).simplify()


def hamiltonians(bonds=common.RING):
    return {"JW": operator(common.map_hamiltonian(jw_creation, bonds)),
            "BK": operator(common.map_hamiltonian(common.bk_creation, bonds))}


def spectrum(op: SparsePauliOp) -> np.ndarray:
    return np.linalg.eigvalsh(op.to_matrix())


def basis_state_circuit(bits: str) -> QuantumCircuit:
    qc = QuantumCircuit(N)
    for q, b in enumerate(bits):
        if b == "1":
            qc.x(q)
    return qc


def build_circuit():
    return basis_state_circuit(common.bk_bits("1010"))


def energy(op: SparsePauliOp, bits: str) -> float:
    return float(np.real(Statevector.from_instruction(basis_state_circuit(bits)).expectation_value(op)))


def occupation_energies(bonds=common.RING):
    ops = hamiltonians(bonds)
    return {occ: (energy(ops["JW"], occ), energy(ops["BK"], common.bk_bits(occ))) for occ in common.OCCUPATIONS}

