"""L6-16 Fermion-to-qubit mappings (Qiskit).

Map a 4-mode fermionic Hamiltonian (hopping on a ring + interaction + on-site energies) to qubits with
Jordan-Wigner (written here) and Bravyi-Kitaev (common.bk_creation). Then, with Qiskit operators:
  * the qubit Hamiltonians have exactly the fermionic spectrum
  * an occupation state |n> prepared with X gates (JW: the bits of n; BK: the bits of B n mod 2)
    has the same energy under both mappings and in the fermionic reference.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_16_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


def jw_creation(j: int) -> dict:
    """a_j^dag = Z_0 ... Z_{j-1} (X_j - i Y_j) / 2."""
    z_string = {q: "Z" for q in range(j)}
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


if __name__ == "__main__":
    ops = hamiltonians()
    ref = np.linalg.eigvalsh(common.fermion_hamiltonian())
    for name in ("JW", "BK"):
        labels = [p.to_label()[::-1] for p in ops[name].paulis]
        weight = max(sum(ch != "I" for ch in lab) for lab in labels)
        print(f"{name}: {len(labels)} Pauli terms, largest weight {weight} | spectrum = fermionic: "
              f"{np.allclose(spectrum(ops[name]), ref)}")
    hop30 = {k: v for k, v in common.map_hamiltonian(jw_creation, [(3, 0)]).items()
             if k not in common.map_hamiltonian(jw_creation, [])}
    print("hopping 3 <-> 0 under JW:", {k: round(float(np.real(v)), 3) for k, v in hop30.items()},
          "(the Z string covers modes 1 and 2)")
    print("lowest 4 energies:", np.round(ref[:4], 5))
    print("occupation | BK bits | E (JW)   | E (BK)   | E (fermionic)")
    for occ, (ej, eb) in occupation_energies().items():
        print(f"{occ}       | {common.bk_bits(occ)}    | {ej:+.5f} | {eb:+.5f} | {common.occupation_energy(occ):+.5f}")
