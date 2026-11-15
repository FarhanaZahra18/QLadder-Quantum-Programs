"""L5-11 Block encoding and QSVT (Qiskit).

Start from the LCU block encoding U of H = M / 2 (L5-10). Interleave d calls to U with d + 1 projector phases
Pi_phi = exp(i phi (2 Pi - I)), Pi = |00><00| on the index qubits. The top-left block becomes a degree-d
polynomial P(H), applied to each eigenvalue of H separately.
  * all phases pi/2  ->  P(H) = i^(d+1) T_d(H)   (qubitization: Chebyshev polynomials)
  * other phases     ->  other polynomials, predicted by single-qubit QSP (common.qsp_poly)
Pi_phi is built from gates: X X, controlled-phase(2 phi), X X, global phase -phi.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, YGate, ZGate
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2


def block_encoding() -> QuantumCircuit:
    t0, ta, tb = common.PREP_ANGLES
    prep = QuantumCircuit(3, name="PREP")
    prep.ry(t0, A0)
    prep.cry(ta, A0, A1, ctrl_state=0)
    prep.cry(tb, A0, A1)
    qc = QuantumCircuit(3, name="U")
    qc.compose(prep, inplace=True)
    for i, gate in ((1, XGate()), (2, YGate()), (3, ZGate())):
        qc.append(gate.control(2, ctrl_state=int(format(i, "02b")[::-1], 2), annotated=True), [A0, A1, S])
    qc.compose(prep.inverse(), inplace=True)
    return qc


def projector_phase(qc, phi: float):
    """exp(i phi (2|00><00| - I)) on the index qubits."""
    angle = 2 * phi
    qc.x([A0, A1])
    qc.cp(angle, A0, A1)
    qc.x([A0, A1])
    qc.global_phase -= angle / 2


def qsvt(phases) -> QuantumCircuit:
    U = block_encoding()
    qc = QuantumCircuit(3)
    projector_phase(qc, phases[-1])                # rightmost operator acts first
    for phi in reversed(phases[:-1]):
        qc.compose(U, inplace=True)
        projector_phase(qc, phi)
    return qc


def build_circuit(phases=common.PHASE_SETS[1]) -> QuantumCircuit:
    return qsvt(phases)


def top_block(qc: QuantumCircuit) -> np.ndarray:
    return Operator(qc).reverse_qargs().data[:2, :2]


def qsvt_block(phases) -> np.ndarray:
    return top_block(qsvt(phases))


def encoded_matrix() -> np.ndarray:
    return top_block(block_encoding())


if __name__ == "__main__":
    print(qsvt([0.5, 0.5]).draw(fold=-1))
    print("H = M / 2, eigenvalues", np.round(common.EIGVALS, 4), "| block of U equals H:", np.allclose(encoded_matrix(), common.H))
    print("d | all phases pi/2: max |block - i^(d+1) T_d(H)|")
    for d in range(1, 5):
        err = np.abs(qsvt_block([np.pi / 2] * (d + 1)) - 1j ** (d + 1) * common.chebyshev_matrix(d)).max()
        print(f"{d} | {err:.2e}")
    print("phases                         | max |QSVT block - QSP prediction|")
    for ph in common.PHASE_SETS:
        print(f"{str(np.round(ph, 3)):30} | {np.abs(qsvt_block(ph) - common.reference_block(ph)).max():.2e}")
