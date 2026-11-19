"""L6-16 Fermion-to-qubit mappings (PennyLane). Same Jordan-Wigner / Bravyi-Kitaev mappings as qiskit_impl.py,
turned into qml.Hamiltonian objects; spectra from qml.matrix, energies from qml.expval on basis states.
(PennyLane also has qml.jordan_wigner / qml.bravyi_kitaev for FermiWord objects; not used here.)
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_16_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}
dev = qml.device("default.qubit", wires=N)


def jw_creation(j: int) -> dict:
    """a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2."""
    z_string = {q: "Z" for q in range(j)}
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


if __name__ == "__main__":
    ops = hamiltonians()
    ref = np.linalg.eigvalsh(common.fermion_hamiltonian())
    for name in ("JW", "BK"):
        print(f"{name}: spectrum = fermionic: {np.allclose(spectrum(ops[name]), ref)}")
    print("occupation | E (JW)   | E (BK)   | E (fermionic)")
    for occ, (ej, eb) in occupation_energies().items():
        print(f"{occ}       | {ej:+.5f} | {eb:+.5f} | {common.occupation_energy(occ):+.5f}")
