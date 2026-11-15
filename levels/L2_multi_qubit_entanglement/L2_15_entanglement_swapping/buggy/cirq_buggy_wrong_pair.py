"""BUGGY VARIANT of L2-15 (Cirq).

Bug: the middle station does its Bell measurement on the WRONG pair (q0, q2 instead of q1, q2).
Now q1 and q3 end up entangled, not q0 and q3, so the (q0, q3) check is random.
"""
import cirq

Q = cirq.LineQubit.range(4)


def build_circuit(corrections: bool = True) -> cirq.Circuit:
    q0, q1, q2, q3 = Q
    c = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1), cirq.H(q2), cirq.CNOT(q2, q3),   # two Bell pairs
                     cirq.CNOT(q0, q2), cirq.H(q0),                                  # BUG: wrong pair, should be q1, q2
                     cirq.measure(q0, key="ma"), cirq.measure(q2, key="mb"))
    if corrections:
        c.append([cirq.X(q3).with_classical_controls("mb"), cirq.Z(q3).with_classical_controls("ma")])
    c.append([cirq.CNOT(q0, q3), cirq.H(q0), cirq.measure(q0, q3, key="chk")])     # check
    return c


def run(shots: int = 1000, seed: int | None = 42, corrections: bool = True):
    res = cirq.Simulator(seed=seed).run(build_circuit(corrections), repetitions=shots)
    chk = {format(k, "02b"): v for k, v in res.histogram(key="chk").items()}
    mid = res.data.groupby(["ma", "mb"]).size()
    return chk, {f"{a}{b}": int(n) for (a, b), n in mid.items()}

