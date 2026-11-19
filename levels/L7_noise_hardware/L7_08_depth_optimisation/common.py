"""L7-08 shared data: a 3-qubit circuit with redundant gates, and a hand count of depth.

Depth  = number of layers when every gate starts as early as its qubits allow.
Width  = number of qubits.
Size   = number of gates.
Redundant pairs: H H, X X and CNOT CNOT cancel; RZ(0.3) RZ(0.5) merge into RZ(0.8).
"""
N = 3
PROGRAM = [("h", 0), ("h", 0), ("rz", 0.3, 1), ("rz", 0.5, 1), ("cx", 0, 1), ("cx", 0, 1),
           ("h", 2), ("cx", 1, 2), ("x", 2), ("x", 2), ("ry", 0.2, 0)]
GHZ = [("h", 0), ("cx", 0, 1), ("cx", 1, 2)]                       # depth 3 = width 3: a weak test input


def qubits(op) -> tuple:
    return op[1:] if op[0] in ("h", "x", "cx") else op[2:]


def depth(ops) -> int:
    level = [0] * N
    for op in ops:
        q = qubits(op)
        layer = max(level[i] for i in q) + 1
        for i in q:
            level[i] = layer
    return max(level)
