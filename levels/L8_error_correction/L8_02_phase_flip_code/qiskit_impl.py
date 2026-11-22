"""L8-02 Phase-flip code (Qiskit).

The bit-flip code of L8-01 in the Hadamard basis: it corrects one Z error. Syndrome in two ancillas,
correction with controlled X gates (between Hadamard layers), Statevector, q0-first.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DATA = (0, 1, 2)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}


def basis_change(qc):
    qc.h(DATA)                                                    # |0>,|1> <-> |+>,|->  (Z errors <-> X errors)


def encode(qc, theta):
    qc.ry(theta, 0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    basis_change(qc)


def syndrome_and_correct(qc, correct=True):
    basis_change(qc)
    qc.cx(0, 3)
    qc.cx(1, 3)
    qc.cx(1, 4)
    qc.cx(2, 4)
    if correct:
        for s, target in TABLE.items():
            if target is not None:
                qc.append(XGate().control(2, ctrl_state=s[::-1]), [3, 4, target])
    basis_change(qc)


def decode(qc, theta):
    basis_change(qc)
    qc.cx(0, 2)
    qc.cx(0, 1)
    qc.ry(-theta, 0)


def build_circuit(theta=1.2, flipped=(1,)) -> QuantumCircuit:
    qc = QuantumCircuit(5)
    encode(qc, theta)
    qc.barrier()
    for q in flipped:
        qc.z(q)
    qc.barrier()
    syndrome_and_correct(qc)
    decode(qc, theta)
    return qc


def syndrome(theta, flipped) -> str:
    qc = QuantumCircuit(5)
    encode(qc, theta)
    for q in flipped:
        qc.z(q)
    syndrome_and_correct(qc, correct=False)
    p = Statevector(qc).reverse_qargs().probabilities_dict()
    best = max(p, key=p.get)
    return best[3:5]


def success(theta, flipped) -> float:
    return float(Statevector(build_circuit(theta, flipped)).probabilities([0])[0])


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    print("Z error on | syndrome | recovered for theta = 0, pi/2, 1.2, pi")
    for err in (None, 0, 1, 2):
        f = [] if err is None else [err]
        print(f"  {str(err):5}    | {syndrome(1.2, f)}       | " + ", ".join(f"{success(t, f):.3f}" for t in common.THETAS))
    print("two Z flips (q0, q1), logical |0>:", round(success(0.0, [0, 1]), 3), " <- the code fails")
    for p in (0.01, 0.1, 0.3):
        print(f"p = {p}: logical error {common.logical_error(success, p):.5f} (3p^2 - 2p^3 = {common.logical_error_model(p):.5f})")
