"""L7-07 shared data: a 4-qubit program, a line device, and a simple greedy router (plain Python).

Device: 0 - 1 - 2 - 3. A CNOT between qubits that are not neighbours is made possible by SWAPs that walk
the control qubit along the shortest path until it sits next to the target. The SWAPs are not undone,
so the routed circuit ends with the logical qubits on different physical qubits (the final layout).
"""
from collections import deque

import numpy as np

N = 4
COUPLING = [(0, 1), (1, 2), (2, 3)]
PROGRAM = [("h", 0), ("cx", 0, 3), ("ry", 0.4, 1), ("cx", 1, 3), ("cx", 2, 0), ("ry", 0.9, 3)]


def coupled(pairs) -> bool:
    allowed = {frozenset(e) for e in COUPLING}
    return all(frozenset(p) in allowed for p in pairs)


def shortest_path(a: int, b: int) -> list:
    nbrs = {q: set() for q in range(N)}
    for u, v in COUPLING:
        nbrs[u].add(v)
        nbrs[v].add(u)
    prev, todo = {a: None}, deque([a])
    while todo:
        q = todo.popleft()
        for n in sorted(nbrs[q]):
            if n not in prev:
                prev[n] = q
                todo.append(n)
    path = [b]
    while path[-1] != a:
        path.append(prev[path[-1]])
    return path[::-1]


def route(program=PROGRAM):
    """Return (routed ops on physical qubits, final layout). layout[l] = physical qubit holding logical l."""
    layout = list(range(N))
    out = []
    for op in program:
        if op[0] == "cx":
            c, t = op[1], op[2]
            path = shortest_path(layout[c], layout[t])
            for a, b in zip(path[:-2], path[1:-1]):          # move the control one step at a time
                out.append(("swap", a, b))
                la, lb = layout.index(a), layout.index(b)
                layout[la], layout[lb] = b, a
            out.append(("cx", layout[c], layout[t]))
        elif op[0] == "h":
            out.append(("h", layout[op[1]]))
        else:
            out.append(("ry", op[1], layout[op[2]]))
    return out, layout


def two_qubit_pairs(ops, names=("cx", "swap")):
    return [op[-2:] for op in ops if op[0] in names]


def layout_matrix(layout) -> np.ndarray:
    """Permutation that moves logical qubit l to physical qubit layout[l] (q0 is the leftmost bit)."""
    m = np.zeros((2 ** N, 2 ** N))
    for i in range(2 ** N):
        bits = [(i >> (N - 1 - k)) & 1 for k in range(N)]
        phys = [0] * N
        for l, p in enumerate(layout):
            phys[p] = bits[l]
        m[int("".join(map(str, phys)), 2), i] = 1
    return m


def same_up_to_phase(u, v) -> bool:
    return bool(np.isclose(abs(np.trace(u.conj().T @ v)) / len(u), 1.0))
