"""BUGGY VARIANT of L2-15 (PennyLane).

Bug: the middle station does its Bell measurement on the WRONG pair (q0, q2 instead of q1, q2).
Now q1 and q3 end up entangled, not q0 and q3, so the (q0, q3) check is random.
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42, corrections: bool = True):
    dev = qml.device("default.qubit", wires=4, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        for a, b in [(0, 1), (2, 3)]:   # two independent Bell pairs
            qml.Hadamard(wires=a)
            qml.CNOT(wires=[a, b])
        qml.CNOT(wires=[0, 2])          # BUG: measures wires 0, 2; the station holds 1 and 2
        qml.Hadamard(wires=0)
        ma = qml.measure(0)
        mb = qml.measure(2)
        if corrections:
            qml.cond(mb, qml.PauliX)(wires=3)
            qml.cond(ma, qml.PauliZ)(wires=3)
        qml.CNOT(wires=[0, 3])          # check: undo a Bell pair on (0, 3)
        qml.Hadamard(wires=0)
        return qml.counts(wires=[0, 3]), qml.counts(op=[ma, mb])

    chk, mid = circuit()
    to_s = lambda k: k if isinstance(k, str) else "".join(str(int(b)) for b in k)
    return ({str(k): int(v) for k, v in chk.items()}, {to_s(k): int(v) for k, v in mid.items()})

