"""L6-06 shared settings and helpers for the barren plateau demo.

Random hardware-efficient circuits (McClean et al., 2018):
    RY(pi/4) on every qubit, then LAYERS x [ RY(t) RZ(t') on every qubit, CZ chain 0-1-2-...-(n-1) ]
For random angles, look at dE/dt_first (the very first RY) by parameter shift, over SAMPLES random circuits.
    global cost  E = <Z Z ... Z>  (all n qubits)    -> Var(dE) shrinks roughly x2 per extra qubit
    local cost   E = <Z0 Z1>      (first two only)  -> Var(dE) stays roughly flat at this depth
The angles come from a seeded numpy generator, so every framework sees exactly the same circuits.
"""
import numpy as np

NS = [2, 3, 4, 5, 6]
LAYERS = 6
SAMPLES = 80
SEED = 11
SHIFT = np.pi / 2


def n_params(n: int) -> int:
    return LAYERS * n * 2


def parity_cost(probs: np.ndarray, n: int, k: int) -> float:
    """<Z ... Z> on the first k qubits; probs indexed q0-first."""
    signs = np.array([(-1) ** format(i, f"0{n}b")[:k].count("1") for i in range(2 ** n)])
    return float(np.dot(probs, signs))


def costs(probs: np.ndarray, n: int):
    return parity_cost(probs, n, n), parity_cost(probs, n, 2)


def variance_table(grad_samples_fn, ns=NS):
    """{n: (Var global, Var local, mean |grad| global)}"""
    out = {}
    for n in ns:
        g = np.array(grad_samples_fn(n))
        out[n] = (float(np.var(g[:, 0])), float(np.var(g[:, 1])), float(np.mean(np.abs(g[:, 0]))))
    return out
