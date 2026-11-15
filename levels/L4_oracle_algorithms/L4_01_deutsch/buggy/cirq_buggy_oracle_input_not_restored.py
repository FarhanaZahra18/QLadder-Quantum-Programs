"""L4-01 BUGGY (cirq): oracle_input_not_restored.

The 'not' oracle forgets its final X, so it maps |x>|y> to |NOT x>|y XOR f(x)>.
Deutsch STILL answers correctly (X on |-> is only a global phase), so the end-to-end test
passes. Only a unit test of the oracle's truth table catches it.
"""
import cirq
import numpy as np

FUNCTIONS = {"const0": (0, 0), "const1": (1, 1), "identity": (0, 1), "not": (1, 0)}
Q = cirq.LineQubit.range(2)


def oracle(f: str, x=Q[0], y=Q[1]):
    if f == "const1":
        return [cirq.X(y)]
    if f == "identity":
        return [cirq.CNOT(x, y)]
    if f == "not":
        return [cirq.X(x),
                cirq.CNOT(x, y),
                ]                    # BUG: x not restored; oracle changes its own input
    return []


def build_circuit(f: str = "not") -> cirq.Circuit:
    return cirq.Circuit(cirq.X(Q[1]), cirq.H.on_each(*Q), *oracle(f), cirq.H(Q[0]))


def _sv(circuit):
    circuit = circuit + cirq.Circuit(cirq.I.on_each(*Q))
    return cirq.Simulator(dtype=np.complex128).simulate(circuit, qubit_order=Q).final_state_vector


def p_balanced(f: str) -> float:
    sv = _sv(build_circuit(f))
    return float(np.sum(np.abs(sv[2:]) ** 2))        # q0 is the leftmost bit: indices 2, 3 have q0 = 1


def deutsch(f: str) -> str:
    return "balanced" if p_balanced(f) > 0.5 else "constant"


def oracle_table(f: str) -> dict[str, str]:
    table = {}
    for x in (0, 1):
        for y in (0, 1):
            prep = [cirq.X(Q[0])] * x + [cirq.X(Q[1])] * y
            sv = _sv(cirq.Circuit(*prep, *oracle(f)))
            table[f"{x}{y}"] = format(int(np.argmax(np.abs(sv))), "02b")
    return table
