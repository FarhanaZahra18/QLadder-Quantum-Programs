# L10-07 · Mutation testing demo

| | |
|---|---|
| Level | L10 Testing & debugging · 10.2 Common bugs |
| Concept | Inject small bugs (mutants) and count how many a test suite catches |
| Qubits | 3 |
| Prerequisites | L10-01, L10-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program: H q0 · CNOT 0→1 · RY(0.9) q2 · CNOT 1→2 · RZ(0.8) q2 · H q2 · T q1.

18 mutants: delete any gate, swap a CNOT, replace a gate (H→X, T→S, T→T†, CNOT→CZ, RZ→P), negate an angle. Two suites run on |000⟩:

| Suite | What it checks | Kills | Score |
|---|---|---|---|
| counts | chi-square of 4000 shots vs the original's probabilities (L10-02) | 12 | 12/17 = 0.706 |
| state | output state equal up to a global phase (L10-01) | 17 | 17/17 = 1.000 |

- **Equivalent mutant:** RZ(0.8) → P(0.8) differs only by a global phase. The unitary check (L10-03) finds it; no test can kill it, so it is left out of the score.
- **Missed by counts:** deleting the second CNOT, negating RZ, and every change to the final T only change phases. Z measurements cannot see them.

## Expected output
```

        ┌───┐                             
q_0: ───┤ H ├─────■───────────────────────
        └───┘   ┌─┴─┐        ┌───┐        
q_1: ───────────┤ X ├──■─────┤ T ├────────
     ┌─────────┐└───┘┌─┴─┐┌──┴───┴──┐┌───┐
q_2: ┤ Ry(0.9) ├─────┤ X ├┤ Rz(0.8) ├┤ H ├
     └─────────┘     └───┘└─────────┘└───┘
mutant             equivalent  killed by counts  killed by state
delete h #0             False              True             True
h -> x #0               False              True             True
delete cx #1            False              True             True
swap cx #1              False              True             True
cx -> cz #1             False              True             True
delete ry #2            False              True             True
negate ry #2            False              True             True
delete cx #3            False             False             True
swap cx #3              False              True             True
cx -> cz #3             False              True             True
delete rz #4            False              True             True
rz -> p #4               True             False            False
negate rz #4            False             False             True
delete h #5             False              True             True
h -> x #5               False              True             True
delete t #6             False             False             True
t -> s #6               False             False             True
t -> tdg #6             False             False             True
18 mutants, 1 equivalent
mutation score, counts suite: 0.706
mutation score, state suite: 1.000

```

## Run it
```
python levels/L10_testing_debugging/L10_07_mutation_testing/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Unitary (equivalence) | `Operator(qc.reverse_bits())` | `qml.matrix(fn, wire_order=...)` | `cirq.unitary` |
| Seeded counts | `sv.seed`, `sample_counts` | `default.qubit(seed=...)`, `qml.counts` | `Simulator(seed=...).run` |
| P gate | `p` | `qml.PhaseShift` | `cirq.ZPowGate(exponent=t/π)` |

All three give the same table of 18 mutants.

## Buggy variant
`buggy/*_equivalent_mutant_counted.py`: the score divides by all 18 mutants, including the equivalent one.

| Test | Catches the bug? |
|---|---|
| which mutants each suite kills | **no** |
| counts suite scores below state suite | **no** |
| score on a set without equivalent mutants | **no** |
| a suite that kills everything scores 1.0 | **yes**: 17/18 = 0.944 |
| exact counts score 12/17 | **yes**: 12/18 = 0.667 |

**Testing lesson:** an equivalent mutant is not a weakness of the suite. Detect equivalent mutants (here with a unitary check) and leave them out, or the score can never reach 1.

## Exercise
Add a third suite that measures in the X basis on every qubit. Which of the five phase-only survivors does it kill? Predict first.

## What I learned
- Inject small bugs (mutants) and count how many a test suite catches.
- Bug to watch for: the score divides by all 18 mutants, including the equivalent one.
- Testing: an equivalent mutant is not a weakness of the suite. Detect equivalent mutants (here with a unitary check) and leave them out, or the score can never reach 1.
