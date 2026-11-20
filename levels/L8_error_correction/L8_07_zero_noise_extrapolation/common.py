"""L8-07 shared data: zero-noise extrapolation (ZNE) by unitary folding.

Program: LAYERS repetitions of  RY(0.4) q0 · RY(0.7) q1 · CNOT 0->1;  observable <Z0 Z1>.
Noise model: after every gate, depolarising noise on each qubit it touched, rho -> (1 - p) rho + p/3 (X rho X +
Y rho Y + Z rho Z), with P1 for one-qubit gates and P2 for the CNOT.
Folding: replace every gate G by G (G^dagger G)^k. The circuit does the same thing, but every gate's noise
happens 2k + 1 times: noise scale factor lambda = 1, 3, 5, ...
Extrapolation to lambda = 0 (Richardson): the polynomial through the measured points, evaluated at 0.
"""
import numpy as np

LAYERS = 3
OPS = [op for _ in range(LAYERS) for op in (("ry", 0.4, 0), ("ry", 0.7, 1), ("cx", 0, 1))]
P1, P2 = 0.005, 0.03
SCALES = (1, 3, 5)


def inverse(op):
    return ("ry", -op[1], op[2]) if op[0] == "ry" else op                   # CNOT is its own inverse


def richardson(scales, values) -> float:
    """Value at lambda = 0 of the polynomial (degree len - 1) through the points."""
    return float(np.polyval(np.polyfit(scales, values, len(scales) - 1), 0.0))


def linear(scales, values) -> float:
    return float(np.polyval(np.polyfit(scales, values, 1), 0.0))
