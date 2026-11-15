"""L4-01 Deutsch's algorithm (Cirq). q0 input, q1 answer qubit. One oracle query."""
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
                cirq.X(x)]           # restore x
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


if __name__ == "__main__":
    print(build_circuit("not"))
    print("f        | f(0) f(1) | true type | P(q0=1) | Deutsch says")
    for f, (f0, f1) in FUNCTIONS.items():
        kind = "constant" if f0 == f1 else "balanced"
        print(f"{f:8} |  {f0}    {f1}  | {kind:9} | {p_balanced(f):7.2f} | {deutsch(f)}")
    print("oracle table for 'not' (xy -> xy):", oracle_table("not"))
