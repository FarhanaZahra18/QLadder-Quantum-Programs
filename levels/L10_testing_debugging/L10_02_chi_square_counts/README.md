# L10-02 · Statistical test on counts

| | |
|---|---|
| Level | L10 Testing & debugging · 10.1 Checking results |
| Concept | Chi-square goodness of fit: when are sampled counts consistent with the expected distribution? |
| Qubits | 2 |
| Prerequisites | L1-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
χ² = Σ (O − E)² / E over outcomes with E > 0, with (number of such outcomes − 1) degrees of freedom; reject if p < 0.01. An outcome with E = 0 that appears is an immediate rejection.

Program: RY(1.0) q0, RY(0.6) q1, CNOT (all four outcomes possible). 4000 shots, 200 seeds:

| Program | Rejected | Mean p |
|---|---|---|
| correct | about 1 % (false alarms, by design) | about 0.5 (p is uniform) |
| angle 0.64 instead of 0.6 | 34–44 % (power) | about 0.1 |
| CNOT missing | 100 % | 0 |

## Expected output
```

         ┌───────┐       ░ ┌─┐   
   q_0: ─┤ Ry(1) ├───■───░─┤M├───
        ┌┴───────┴┐┌─┴─┐ ░ └╥┘┌─┐
   q_1: ┤ Ry(0.6) ├┤ X ├─░──╫─┤M├
        └─────────┘└───┘ ░  ║ └╥┘
meas: 2/════════════════════╩══╩═
                            0  1 
expected probabilities: {'00': 0.7029, '01': 0.0673, '10': 0.0201, '11': 0.2098}
seed 0 counts {'00': 2815, '10': 104, '01': 253, '11': 828}: chi2 = 8.107, dof = 3, p = 0.044
program        rejected (p < 0.01)  mean p   over 200 seeds
correct                      0.015   0.511
slightly_off                 0.440   0.095
missing_cx                   1.000   0.000

```

## Run it
```
python levels/L10_testing_debugging/L10_02_chi_square_counts/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Seeded counts | `sv.seed(s)`, `sample_counts(n)`; keys q1 q0 | new `default.qubit(seed=s)` per seed, `qml.set_shots`, `qml.counts` | `Simulator(seed=s).run(c, repetitions=n)` |
| p-value | `scipy.stats.chi2.sf` (scipy is a Qiskit dependency) | same | same |

The three frameworks draw different random samples, so rejection rates differ a little between them.

## Buggy variant
`buggy/*_wrong_degrees_of_freedom.py`: dof = number of outcomes, forgetting the − 1.

| Test | Catches the bug? |
|---|---|
| correct program passes | **no**: passes even more often |
| CNOT missing is rejected | **no** |
| χ² statistic | **no**: unchanged |
| p at the 1 % critical value | **yes**: 0.023 |
| mean p on the correct program ≈ 0.5 | **yes**: about 0.63 |
| power against the small angle error | **yes**: drops by 8–15 points |

**Testing lesson:** a too-lenient test passes every "correct program" check. Check its calibration: p-values must be uniform under a correct program, and one known value must come out exactly.

## Exercise
How many shots would you need to catch the 0.04 angle error in about 90 % of runs? Predict how power grows with shots, then try 8000 and 16000.

## What I learned
- Chi-square goodness of fit: when are sampled counts consistent with the expected distribution?.
- Bug to watch for: dof = number of outcomes, forgetting the − 1.
- Testing: a too-lenient test passes every "correct program" check. Check its calibration: p-values must be uniform under a correct program, and one known value must come out exactly.
