# L10-01 · Statevector assertions

| | |
|---|---|
| Level | L10 Testing & debugging · 10.1 Checking results |
| Concept | Exact checks on the simulator, statistical checks on sampled counts |
| Qubits | 2 |
| Prerequisites | L1-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program under test: RY(1.2) on q0, CNOT → cos(0.6)|00⟩ + sin(0.6)|11⟩. Three assertion helpers are applied to it and to broken variants:

| Variant | State equal (up to global phase) | Probabilities equal | Counts consistent (5σ) |
|---|---|---|---|
| correct | ✓ | ✓ | ✓ |
| × −1 global phase (XZXZ) | ✓ | ✓ | ✓ |
| Z on q0 (relative phase) | ✗ | ✓ | ✓ |
| CNOT missing | ✗ | ✗ | ✗ |

- **State check:** |⟨expected|actual⟩| = 1, so a global phase is accepted.
- **Counts check:** every outcome within 5 binomial standard deviations of shots × p, and impossible outcomes absent. With 1000 shots the correct program passes for all 20 seeds.
- Only the exact state check sees a relative phase; counts and probabilities cannot.

## Expected output
```

     ┌─────────┐     
q_0: ┤ Ry(1.2) ├──■──
     └─────────┘┌─┴─┐
q_1: ───────────┤ X ├
                └───┘
variant         state ok probs ok counts ok (seed 0)  counts
correct             True     True               True  {'00': 662, '11': 338}
global_phase        True     True               True  {'00': 662, '11': 338}
relative_phase     False     True               True  {'00': 662, '11': 338}
missing_cx         False    False              False  {'00': 662, '10': 338}
correct program accepted for 20 of 20 seeds; expected counts {'00': 681.2, '11': 318.8}

```

## Run it
```
python levels/L10_testing_debugging/L10_01_statevector_assertions/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Exact state | `Statevector(qc.reverse_bits())` | `qml.state()` | `Simulator().simulate(...)` |
| Seeded counts | `sv.seed(s)`, `sv.sample_counts(n)`; keys are q1 q0 | `qml.device(..., seed=s)`, `qml.set_shots(n)`, `qml.counts` | `Simulator(seed=s).run(c, repetitions=n)` |

A PennyLane device with a seed gives different counts on each call, so a new device is made per seed.

## Buggy variant
`buggy/*_exact_counts_assertion.py`: the counts check demands counts == round(shots × p).

| Test | Catches the bug? |
|---|---|
| deterministic outcome (\|11⟩) | **no**: counts are exact there |
| rejects the program with the CNOT missing | **no**: still rejected |
| state assertions | **no** |
| correct program, 20 seeds | **yes**: rejected almost every time |
| counts one shot away from the expected value | **yes**: rejected |

**Testing lesson:** a test that a correct program cannot pass is also a bug. Check that your assertions accept the correct program, not only that they reject wrong ones.

## Exercise
With 100 shots instead of 1000, how far from 68 counts of 00 can a correct run land before the 5σ check fails? Predict, then check.

## What I learned
- Exact checks on the simulator, statistical checks on sampled counts.
- Bug to watch for: the counts check demands counts == round(shots × p).
- Testing: a test that a correct program cannot pass is also a bug. Check that your assertions accept the correct program, not only that they reject wrong ones.
