"""L4-01 BUGGY (pennylane): oracle_input_not_restored.

The 'not' oracle forgets its final X, so it maps |x>|y> to |NOT x>|y XOR f(x)>.
Deutsch STILL answers correctly (X on |-> is only a global phase), so the end-to-end test
passes. Only a unit test of the oracle's truth table catches it.
"""
import numpy as np
import pennylane as qml

FUNCTIONS = {"const0": (0, 0), "const1": (1, 1), "identity": (0, 1), "not": (1, 0)}
dev = qml.device("default.qubit", wires=2)


def oracle(f: str, x: int = 0, y: int = 1):
    if f == "const1":
        qml.PauliX(wires=y)
    elif f == "identity":
        qml.CNOT(wires=[x, y])
    elif f == "not":
        qml.PauliX(wires=x)
        qml.CNOT(wires=[x, y])
        pass                         # BUG: x not restored; oracle changes its own input


@qml.qnode(dev)
def _deutsch(f):
    qml.PauliX(wires=1)
    qml.Hadamard(wires=0)
    qml.Hadamard(wires=1)
    oracle(f)
    qml.Hadamard(wires=0)
    return qml.probs(wires=0)


@qml.qnode(dev)
def _oracle_only(f, x, y):
    qml.BasisState(np.array([x, y]), wires=[0, 1])
    oracle(f)
    return qml.probs(wires=[0, 1])


def p_balanced(f: str) -> float:
    return float(_deutsch(f)[1])


def deutsch(f: str) -> str:
    return "balanced" if p_balanced(f) > 0.5 else "constant"


def oracle_table(f: str) -> dict[str, str]:
    return {f"{x}{y}": format(int(np.argmax(_oracle_only(f, x, y))), "02b") for x in (0, 1) for y in (0, 1)}
