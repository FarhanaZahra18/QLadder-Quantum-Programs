"""L10-07 shared data: mutation testing of a 3-qubit program.

Mutation testing measures how good a TEST SUITE is: make many small changes (mutants) to the program, run the
suite on each, and count how many mutants it "kills" (a test fails). Mutation operators used here:
    delete one gate; swap control and target of a CNOT; replace a gate (H -> X, T -> S, T -> Tdg, CNOT -> CZ,
    RZ -> P); negate a rotation angle.
Some mutants do exactly what the original does (equivalent mutants): RZ(t) -> P(t) only adds a global phase.
No test can kill them, so they are found with a unitary check (L10-03) and left out of the score:
    mutation score = killed / (all mutants - equivalent mutants)
Two suites, both run on the input |000>:
    counts  chi-square test (L10-02) of 4000 seeded shots against the original's probabilities
    state   the output state equals the original's up to a global phase (L10-01)
"""
PROGRAM = [("h", 0), ("cx", 0, 1), ("ry", 0.9, 2), ("cx", 1, 2), ("rz", 0.8, 2), ("h", 2), ("t", 1)]
N = 3
SHOTS = 4000
SEED = 2
ALPHA = 0.01
REPLACE = {"h": ["x"], "t": ["s", "tdg"], "rz": ["p"], "cx": ["cz"]}
OUTCOMES = tuple(format(i, "03b") for i in range(8))               # q0 first


def mutants(ops=PROGRAM):
    """[(name, ops)] for every single mutation of the program."""
    out = []
    for i, op in enumerate(ops):
        out.append((f"delete {op[0]} #{i}", ops[:i] + ops[i + 1:]))
        if op[0] == "cx":
            out.append((f"swap cx #{i}", ops[:i] + [("cx", op[2], op[1])] + ops[i + 1:]))
        for new in REPLACE.get(op[0], []):
            out.append((f"{op[0]} -> {new} #{i}", ops[:i] + [(new,) + op[1:]] + ops[i + 1:]))
        if op[0] in ("rz", "ry"):
            out.append((f"negate {op[0]} #{i}", ops[:i] + [(op[0], -op[1]) + op[2:]] + ops[i + 1:]))
    return out


EXPECTED_EQUIVALENT = {"rz -> p #4"}
EXPECTED_ONLY_STATE = {"delete cx #3", "negate rz #4", "delete t #6", "t -> s #6", "t -> tdg #6"}
