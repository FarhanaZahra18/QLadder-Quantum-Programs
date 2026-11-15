"""L3-11 Parameterised circuits (Cirq).

Parameters are sympy Symbols; values are supplied with a cirq.ParamResolver (a dict by name).
Sweeps: cirq.Linspace("theta", 0, pi, 5) runs the circuit for many values at once.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit(0)
THETA, PHI = sympy.Symbol("theta"), sympy.Symbol("phi")
TEMPLATE = cirq.Circuit(cirq.rx(PHI)(Q), cirq.ry(THETA)(Q))
SIM = cirq.Simulator(dtype=np.complex128)


def resolver(theta: float, phi: float) -> cirq.ParamResolver:
    return cirq.ParamResolver({"theta": theta, "phi": phi})


def expectations(theta: float, phi: float) -> tuple[float, float]:
    obs = [cirq.Z(Q), cirq.X(Q)]
    z, x = SIM.simulate_expectation_values(TEMPLATE, observables=obs, param_resolver=resolver(theta, phi))
    return float(z.real), float(x.real)


def exp_z(theta, phi):
    return expectations(theta, phi)[0]


def gradient(theta: float, phi: float):
    return common.parameter_shift(exp_z, theta, phi)


def sweep_z(phi: float, n: int = 5):
    sweep = cirq.Linspace("theta", 0, np.pi, n) * cirq.Points("phi", [phi])
    results = SIM.simulate_expectation_values_sweep(TEMPLATE, observables=[cirq.Z(Q)], params=sweep)
    return [float(r[0].real) for r in results]


if __name__ == "__main__":
    print(TEMPLATE)
    print("theta | phi  | <Z>    <X>    | exact <Z>  <X>")
    for theta, phi in [(0, 0), (np.pi / 2, 0), (0.3, 1.1), (1.1, 0.3)]:
        z, x = expectations(theta, phi)
        print(f"{theta:.2f}  | {phi:.2f} | {z:+.3f} {x:+.3f} | {common.exp_z(theta, phi):+.3f}     {common.exp_x(theta, phi):+.3f}")
    print("sweep theta (phi = 0):", [round(v, 3) for v in sweep_z(0.0)])
    g = gradient(0.3, 1.1)
    print(f"parameter-shift gradient at (0.3, 1.1): ({g[0]:+.4f}, {g[1]:+.4f})")
