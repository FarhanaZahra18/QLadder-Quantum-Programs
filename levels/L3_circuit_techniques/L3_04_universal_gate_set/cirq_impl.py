"""L3-04 Universal gate set (Cirq).

Same constructions from {H, T, T-dagger, CNOT} only. T-dagger is cirq.T**-1.
Unitaries via cirq.unitary(circuit). Part 2 (approximation) uses common.py.
"""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l3_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

ALLOWED = {"h", "t", "tdg", "cx"}
NAMES = ["S", "Z", "X", "Y", "CZ", "SWAP", "Toffoli"]
NQ = {"CZ": 2, "SWAP": 2, "Toffoli": 3}
TDG = cirq.T ** -1


def _toffoli(a, b, c):
    return [cirq.H(c), cirq.CNOT(b, c), TDG(c), cirq.CNOT(a, c), cirq.T(c), cirq.CNOT(b, c), TDG(c),
            cirq.CNOT(a, c), cirq.T(b), cirq.T(c), cirq.H(c),
            cirq.CNOT(a, b), cirq.T(a), TDG(b), cirq.CNOT(a, b)]


def construct(name: str) -> cirq.Circuit:
    q = cirq.LineQubit.range(NQ.get(name, 1))
    Zs = [cirq.T(q[0])] * 4
    ops = {
        "S": lambda: [cirq.T(q[0])] * 2,
        "Z": lambda: Zs,
        "X": lambda: [cirq.H(q[0]), *Zs, cirq.H(q[0])],
        "Y": lambda: [TDG(q[0])] * 2 + [cirq.H(q[0]), *Zs, cirq.H(q[0])] + [cirq.T(q[0])] * 2,
        "CZ": lambda: [cirq.H(q[1]), cirq.CNOT(q[0], q[1]), cirq.H(q[1])],
        "SWAP": lambda: [cirq.CNOT(q[0], q[1]), cirq.CNOT(q[1], q[0]), cirq.CNOT(q[0], q[1])],
        "Toffoli": lambda: _toffoli(*q),
    }[name]()
    return cirq.Circuit(ops)


def builtin(name: str) -> cirq.Circuit:
    q = cirq.LineQubit.range(NQ.get(name, 1))
    return cirq.Circuit({"S": cirq.S, "Z": cirq.Z, "X": cirq.X, "Y": cirq.Y, "CZ": cirq.CZ,
                         "SWAP": cirq.SWAP, "Toffoli": cirq.TOFFOLI}[name](*q))


def _pair(name):
    q = cirq.LineQubit.range(NQ.get(name, 1))
    return construct(name).unitary(qubit_order=q), builtin(name).unitary(qubit_order=q)


def error(name: str) -> float:
    return common.distance(*_pair(name))


def classical_match(name: str) -> bool:
    """Same truth table on basis inputs (what a classical test would check)."""
    return common.same_classical_action(*_pair(name))


def _canon(gate) -> str:
    for g, n in ((cirq.H, "h"), (cirq.T, "t"), (TDG, "tdg"), (cirq.CNOT, "cx")):
        if gate == g:
            return n
    return str(gate)


def gates_used(name: str) -> set[str]:
    return {_canon(op.gate) for op in construct(name).all_operations()}


def t_count(name: str) -> int:
    return sum(_canon(op.gate) in ("t", "tdg") for op in construct(name).all_operations())


if __name__ == "__main__":
    print(construct("Toffoli"))
    print("gate    | gates used          | T-count | error vs built-in")
    for g in NAMES:
        print(f"{g:7} | {','.join(sorted(gates_used(g))):19} | {t_count(g):7} | {error(g):.1e}")
    print("\nApproximating Rz(0.4) with {H, T} words:")
    for L in (5, 10, 15, 20):
        word, err = common.best_ht_word(common.rz(0.4), L)
        print(f"  length <= {L:2}: error {err:.4f}  best word {word}")
