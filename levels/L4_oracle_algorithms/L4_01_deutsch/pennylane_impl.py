"""L4-01 Deutsch's algorithm (PennyLane). q0 input, q1 answer qubit. One oracle query."""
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
        qml.PauliX(wires=x)          # restore x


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


if __name__ == "__main__":
    print("f        | f(0) f(1) | true type | P(q0=1) | Deutsch says")
    for f, (f0, f1) in FUNCTIONS.items():
        kind = "constant" if f0 == f1 else "balanced"
        print(f"{f:8} |  {f0}    {f1}  | {kind:9} | {p_balanced(f):7.2f} | {deutsch(f)}")
    print("oracle table for 'not' (xy -> xy):", oracle_table("not"))
