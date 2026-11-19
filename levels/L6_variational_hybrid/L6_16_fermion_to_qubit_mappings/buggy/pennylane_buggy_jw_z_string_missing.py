"""L6-16 BUGGY (pennylane): jw_z_string_missing.

The Jordan-Wigner creation operator drops its Z string, so the "fermions" no longer anticommute on
different modes (they become hard-core bosons). Number operators n_j and nearest-neighbour hopping on an
open chain do not need the string, so energies of occupation states and the CHAIN spectrum are still right.
Only hopping between modes that are not neighbours (the ring bond 3-0) gets the wrong sign.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_16_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}
dev = qml.device("default.qubit", wires=N)


def jw_creation(j: int) -> dict:
    """a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2."""
    z_string = {}                           # BUG: Jordan-Wigner Z string left out (signs of fermion swaps lost)
    return {common.string({**z_string, j: "X"}): 0.5, common.string({**z_string, j: "Y"}): -0.5j}


def _term(label):
    ops = [_OPS[ch](wires=q) for q, ch in enumerate(label) if ch != "I"]
    if not ops:
        return qml.Identity(wires=0)
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


def operator(pauli_sum: dict):
    for v in pauli_sum.values():
        assert abs(np.imag(v)) < 1e-12                  # a Hermitian Hamiltonian has real Pauli coefficients
    return qml.Hamiltonian([float(np.real(v)) for v in pauli_sum.values()], [_term(k) for k in pauli_sum])


def hamiltonians(bonds=common.RING):
    return {"JW": operator(common.map_hamiltonian(jw_creation, bonds)),
            "BK": operator(common.map_hamiltonian(common.bk_creation, bonds))}


def spectrum(op) -> np.ndarray:
    return np.linalg.eigvalsh(qml.matrix(op, wire_order=range(N)))


@qml.qnode(dev)
def _energy(op, bits):
    qml.BasisState(np.array([int(b) for b in bits]), wires=range(N))
    return qml.expval(op)


def energy(op, bits: str) -> float:
    return float(_energy(op, bits))


def occupation_energies(bonds=common.RING):
    ops = hamiltonians(bonds)
    return {occ: (energy(ops["JW"], occ), energy(ops["BK"], common.bk_bits(occ))) for occ in common.OCCUPATIONS}

