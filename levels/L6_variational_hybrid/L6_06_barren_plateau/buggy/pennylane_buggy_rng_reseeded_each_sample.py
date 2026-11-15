"""L6-06 BUGGY (pennylane): rng_reseeded_each_sample.

The random generator is re-created with the same seed for every sample, so all 80 "random" circuits are
the same circuit. Every gradient sample is identical and the variance is exactly 0 for every n.
That looks like a perfect barren plateau, so a test that only checks "the variance is tiny" passes.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
_NODES = {}


def _node(n: int):
    if n not in _NODES:
        @qml.qnode(qml.device("default.qubit", wires=n))
        def node(params):
            p = params.reshape(common.LAYERS, n, 2)
            for k in range(n):
                qml.RY(np.pi / 4, wires=k)
            for layer in p:
                for k in range(n):
                    qml.RY(layer[k, 0], wires=k)
                    qml.RZ(layer[k, 1], wires=k)
                for k in range(n - 1):
                    qml.CZ(wires=[k, k + 1])
            return qml.probs(wires=range(n))
        _NODES[n] = node
    return _NODES[n]


def probs(params, n: int) -> np.ndarray:
    return np.asarray(_node(n)(np.asarray(params)))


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

