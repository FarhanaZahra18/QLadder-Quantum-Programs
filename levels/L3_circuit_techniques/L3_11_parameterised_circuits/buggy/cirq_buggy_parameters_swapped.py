"""L3-11 BUGGY (cirq): parameters_swapped.

The values for theta and phi are bound to the wrong parameters. <Z> = cos(theta) cos(phi)
is symmetric, so <Z> and its gradient look perfect; only an asymmetric observable (<X>) shows it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit(0)
THETA, PHI = sympy.Symbol("theta"), sympy.Symbol("phi")
TEMPLATE = cirq.Circuit(cirq.rx(PHI)(Q), cirq.ry(THETA)(Q))
SIM = cirq.Simulator(dtype=np.complex128)


def resolver(theta: float, phi: float) -> cirq.ParamResolver:
    return cirq.ParamResolver(dict(zip(sorted(cirq.parameter_names(TEMPLATE)), [theta, phi])))  # BUG: sorted names are (phi, theta)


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
