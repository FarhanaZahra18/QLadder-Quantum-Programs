"""L6-06 BUGGY (cirq): rng_reseeded_each_sample.

The random generator is re-created with the same seed for every sample, so all 80 "random" circuits are
the same circuit. Every gradient sample is identical and the variance is exactly 0 for every n.
That looks like a perfect barren plateau, so a test that only checks "the variance is tiny" passes.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SIM = cirq.Simulator(dtype=np.complex128)


def circuit(params, n: int) -> cirq.Circuit:
    q = cirq.LineQubit.range(n)
    p = np.asarray(params).reshape(common.LAYERS, n, 2)
    ops = [cirq.ry(np.pi / 4).on(x) for x in q]
    for layer in p:
        for k in range(n):
            ops += [cirq.ry(layer[k, 0]).on(q[k]), cirq.rz(layer[k, 1]).on(q[k])]
        ops += [cirq.CZ(q[k], q[k + 1]) for k in range(n - 1)]
    return cirq.Circuit(ops)


def probs(params, n: int) -> np.ndarray:
    s = SIM.simulate(circuit(params, n), qubit_order=cirq.LineQubit.range(n)).final_state_vector
    return np.abs(s) ** 2


def sample_params(n: int, samples: int = common.SAMPLES):
    rng = np.random.default_rng(common.SEED + n)
    return [np.random.default_rng(common.SEED + n).uniform(0, 2 * np.pi, common.n_params(n)) for _ in range(samples)]   # BUG: re-seeded every time


def grad_first(params, n: int):
    e = np.zeros(len(params))
    e[0] = common.SHIFT
    plus, minus = common.costs(probs(params + e, n), n), common.costs(probs(params - e, n), n)
    return [(a - b) / 2 for a, b in zip(plus, minus)]


def grad_samples(n: int):
    return [grad_first(p, n) for p in sample_params(n)]


def table(ns=common.NS):
    return common.variance_table(grad_samples, ns)

