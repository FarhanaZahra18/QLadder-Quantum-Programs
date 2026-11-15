"""L2-15 Entanglement swapping (PennyLane).

Two Bell pairs (0,1) and (2,3). Bell measurement on 1, 2; corrections on 3. Then (0, 3) is |Phi+>.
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
        qml.CNOT(wires=[1, 2])          # middle station: Bell measurement on 1, 2
        qml.Hadamard(wires=1)
        ma = qml.measure(1)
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


if __name__ == "__main__":
    chk, mid = run()
    print("With corrections:    check (q0 q3) =", chk, "  middle station bits =", mid)
    print("Without corrections: check (q0 q3) =", run(corrections=False)[0], " <- a random Bell state each time")
