# L4-06 · Grover search, 3 qubits: optimal iterations

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.2 Search |
| Concept | Success rises, peaks, then falls: choose k from N and M |
| Qubits | 3 |
| Prerequisites | L4-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
N = 8 items, M of them marked. Each Grover iteration rotates the state a fixed angle 2θ towards the marked items, where **θ = asin(√(M/N))**.

**P(success) after k iterations = sin²((2k + 1)θ).** It goes up, then **back down**. More iterations is not better.

| M marked | θ | Best k = ⌊π / 4θ⌋ | P at best k |
|---|---|---|---|
| 1 | 20.7° | 2 | 0.945 |
| 2 | 30° | 1 | 1.000 |
| 3 | 37.8° | 1 | 0.844 |

For large N this is about (π/4)·√(N/M) iterations, versus about N/M guesses classically: a **quadratic** speed-up.

The formula picks the **first** peak, the cheapest. Later peaks can be higher (for M = 3, k = 3 gives 0.99), but each extra iteration costs another oracle call. The oracle flips the sign of every marked item (one CCZ with X gates around it per item); the diffusion is as in L4-05, with CCZ.

![success vs iterations](success_vs_iterations.png)

## Expected output
```

marked               | M | best k | P(success) for k = 0..6                    | at best k
['101']              | 1 |   2    | [0.125, 0.781, 0.945, 0.33, 0.012, 0.548, 1.0] | 0.945
['000']              | 1 |   2    | [0.125, 0.781, 0.945, 0.33, 0.012, 0.548, 1.0] | 0.945
['011', '110']       | 2 |   1    | [0.25, 1.0, 0.25, 0.25, 1.0, 0.25, 0.25] | 1.000
['001', '010', '111'] | 3 |   1    | [0.375, 0.844, 0.023, 0.99, 0.119, 0.677, 0.571] | 0.844

```
Every number matches sin²((2k+1)θ) exactly (tested for k = 0…6).

## Run it
```
python levels/L4_oracle_algorithms/L4_06_grover_3_qubits/qiskit_impl.py
python levels/L4_oracle_algorithms/L4_06_grover_3_qubits/plot_success.py
```

## Framework differences
| CCZ | Code |
|---|---|
| Qiskit | `h(2); ccx(0, 1, 2); h(2)` (or `ZGate().control(2)`) |
| PennyLane | `qml.CCZ(wires=[0, 1, 2])` |
| Cirq | `cirq.CCZ(q0, q1, q2)` |

## Buggy variant
`buggy/*_iterations_ignore_marked_count.py`: the iteration count uses √N instead of √(N/M), i.e. it assumes one marked item. The quantum circuit is correct; only the classical choice of k is wrong.

| Marked items | k used | P(success) | Catches the bug? |
|---|---|---|---|
| 1 (the usual test) | 2 | 0.945 | no |
| 2 | 2 (should be 1) | 0.25 instead of 1.0 | **yes** |
| 3 | 2 (should be 1) | 0.023 instead of 0.844 | **yes** |

**Testing lesson:** "too many iterations" is worse than too few. Test with more than one marked item, because single-solution tests are the norm and hide this.

## Exercise
Run `plot_success.py`. Then mark 4 of the 8 items (M = N/2). What is θ, and why can Grover not help at all?

## What I learned
- Success rises, peaks, then falls: choose k from N and M.
- Bug to watch for: the iteration count uses √N instead of √(N/M), i.e. it assumes one marked item.
- Testing: "too many iterations" is worse than too few. Test with more than one marked item, because single-solution tests are the norm and hide this.
