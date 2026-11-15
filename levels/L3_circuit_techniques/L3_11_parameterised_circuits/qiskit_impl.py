"""L3-11 Parameterised circuits (Qiskit).

Build the circuit ONCE with symbols, then bind numbers many times:
    RX(phi) -> RY(theta) on |0>       <Z> = cos(theta) cos(phi),  <X> = sin(theta) cos(phi)
Uses: sweeping a parameter, and the PARAMETER-SHIFT rule for gradients
    d<Z>/dtheta = [ <Z>(theta + pi/2) - <Z>(theta - pi/2) ] / 2
which is how variational algorithms (VQE, QAOA, QML in L6) train on real hardware.
!! qc.parameters is sorted ALPHABETICALLY (phi before theta), not in creation order.
   Bind with a dict {parameter: value}, never a bare list.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA, PHI = Parameter("theta"), Parameter("phi")


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.rx(PHI, 0)
    qc.ry(THETA, 0)
    return qc


TEMPLATE = build_circuit()


def bind(theta: float, phi: float) -> QuantumCircuit:
    return TEMPLATE.assign_parameters({THETA: theta, PHI: phi})


def expectations(theta: float, phi: float) -> tuple[float, float]:
    sv = Statevector.from_instruction(bind(theta, phi))
    return (float(sv.expectation_value(SparsePauliOp("Z")).real),
            float(sv.expectation_value(SparsePauliOp("X")).real))


def exp_z(theta, phi):
    return expectations(theta, phi)[0]


def gradient(theta: float, phi: float):
    return common.parameter_shift(exp_z, theta, phi)


if __name__ == "__main__":
    print(TEMPLATE.draw())
    print("parameters (Qiskit's order):", list(TEMPLATE.parameters))
    print("theta | phi  | <Z>    <X>    | exact <Z>  <X>")
    for theta, phi in [(0, 0), (np.pi / 2, 0), (0.3, 1.1), (1.1, 0.3)]:
        z, x = expectations(theta, phi)
        print(f"{theta:.2f}  | {phi:.2f} | {z:+.3f} {x:+.3f} | {common.exp_z(theta, phi):+.3f}     {common.exp_x(theta, phi):+.3f}")
    print("sweep theta (phi = 0):", [round(exp_z(t, 0), 3) for t in np.linspace(0, np.pi, 5)])
    g = gradient(0.3, 1.1)
    print(f"parameter-shift gradient at (0.3, 1.1): ({g[0]:+.4f}, {g[1]:+.4f})  exact {tuple(round(float(v), 4) for v in common.grad_z(0.3, 1.1))}")
