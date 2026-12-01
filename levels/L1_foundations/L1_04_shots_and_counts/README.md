# L1-04 · Shots and counts

| | |
|---|---|
| Level | L1 Foundations · 1.1 Qubits & measurement |
| Concept | The Born rule from sampling: more shots, better estimate |
| Qubits | 1 |
| Prerequisites | L1-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Runs the H circuit from L1-03 with 10, 100, 1000 and 10,000 shots and estimates P(1) = (count of "1") / shots.
The true value is 0.5. The estimate is never exact, but it gets closer as shots increase.

**Rule of thumb:** the typical error is 0.5 / √shots. 100× more shots → 10× smaller error.

| Shots | Typical error |
|---|---|
| 10 | ±0.16 |
| 100 | ±0.05 |
| 1,000 | ±0.016 |
| 10,000 | ±0.005 |

## Expected output (Qiskit, seed 42)
```
    10 shots: P(1) ~ 0.6000   error = 0.1000
   100 shots: P(1) ~ 0.4700   error = 0.0300
  1000 shots: P(1) ~ 0.4970   error = 0.0030
 10000 shots: P(1) ~ 0.4985   error = 0.0015
```
With no seed your numbers change, but the error stays about the size shown in the table.

## Run it
```
python levels/L1_foundations/L1_04_shots_and_counts/qiskit_impl.py
python levels/L1_foundations/L1_04_shots_and_counts/plot_convergence.py
```
The plot script runs each experiment 30 times and saves `shots_convergence.png`: the dots squeeze toward 0.5 as shots grow.

![Estimates of P(1) converge to 0.5 as shots increase](shots_convergence.png)

## Framework differences
- **Qiskit & PennyLane** call them *shots*; **Cirq** calls them *repetitions*.

## Buggy variant
`buggy/*_hardcoded_shots.py`: divides by a hard-coded `1000` instead of `shots`.
It looks fine at exactly 1000 shots and is wrong everywhere else (P(1) > 1 at 10,000 shots!).
A classic bug: the quantum part is right, the classical post-processing is wrong.

## Exercise
How many shots do you need for a typical error of 0.001? (Hint: solve 0.5/√N = 0.001.)

## What I learned
- The Born rule from sampling: more shots, better estimate.
- Bug to watch for: divides by a hard-coded `1000` instead of `shots`.
