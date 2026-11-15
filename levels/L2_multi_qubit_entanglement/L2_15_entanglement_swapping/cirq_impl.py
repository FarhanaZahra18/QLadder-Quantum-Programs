"""L2-15 Entanglement swapping (Cirq).

Two Bell pairs (0,1) and (2,3). Bell measurement on 1, 2; corrections on 3. Then (0, 3) is |Phi+>.
"""
import cirq

Q = cirq.LineQubit.range(4)


def build_circuit(corrections: bool = True) -> cirq.Circuit:
    q0, q1, q2, q3 = Q
    c = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1), cirq.H(q2), cirq.CNOT(q2, q3),   # two Bell pairs
                     cirq.CNOT(q1, q2), cirq.H(q1),                                  # middle station
                     cirq.measure(q1, key="ma"), cirq.measure(q2, key="mb"))
    if corrections:
        c.append([cirq.X(q3).with_classical_controls("mb"), cirq.Z(q3).with_classical_controls("ma")])
    c.append([cirq.CNOT(q0, q3), cirq.H(q0), cirq.measure(q0, q3, key="chk")])     # check
    return c


def run(shots: int = 1000, seed: int | None = 42, corrections: bool = True):
    res = cirq.Simulator(seed=seed).run(build_circuit(corrections), repetitions=shots)
    chk = {format(k, "02b"): v for k, v in res.histogram(key="chk").items()}
    mid = res.data.groupby(["ma", "mb"]).size()
    return chk, {f"{a}{b}": int(n) for (a, b), n in mid.items()}


if __name__ == "__main__":
    print(build_circuit())
    chk, mid = run()
    print("With corrections:    check (q0 q3) =", chk, "  middle station bits =", mid)
    print("Without corrections: check (q0 q3) =", run(corrections=False)[0], " <- a random Bell state each time")
