"""L6-16 Fermion-to-qubit mappings (Cirq). Same Jordan-Wigner / Bravyi-Kitaev mappings as qiskit_impl.py,
turned into cirq.PauliSum objects; spectra from PauliSum.matrix, energies from simulate_expectation_values.
(OpenFermion, Cirq's chemistry companion, has these mappings built in; not used, to keep the pinned packages.)
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_16_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def jw_creation(j: int) -> dict:
    """a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2."""
    z_string = {q: "Z" for q in range(j)}
    return {common.string({**z_string, j: "X"}): 0.5, common.string({**z_string, j: "Y"}): -0.5j}


def operator(pauli_sum: dict) -> cirq.PauliSum:
    total = cirq.PauliSum()
    for label, c in pauli_sum.items():
        total += cirq.PauliString({Q[q]: _OPS[ch] for q, ch in enumerate(label) if ch != "I"}, coefficient=c)
    return total


def hamiltonians(bonds=common.RING):
    return {"JW": operator(common.map_hamiltonian(jw_creation, bonds)),
            "BK": operator(common.map_hamiltonian(common.bk_creation, bonds))}


def spectrum(op: cirq.PauliSum) -> np.ndarray:
    return np.linalg.eigvalsh(op.matrix(Q))


def energy(op: cirq.PauliSum, bits: str) -> float:
    c = cirq.Circuit([cirq.X(Q[q]) for q, b in enumerate(bits) if b == "1"] + [cirq.I(q) for q in Q])
    return float(np.real(SIM.simulate_expectation_values(c, observables=[op], qubit_order=Q)[0]))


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
