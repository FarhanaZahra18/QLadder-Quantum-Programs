# L7-11 · Randomised benchmarking

| | |
|---|---|
| Level | L7 Noise & hardware · 7.3 Devices & benchmarking |
| Concept | Measure the average error per gate with random Clifford sequences that should undo themselves |
| Qubits | 1 |
| Prerequisites | L7-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Step | Here |
|---|---|
| Gate set | the 24 one-qubit Cliffords, each written with H and S (found by a search, at most 6 gates) |
| Sequence | m random Cliffords, then the recovery Clifford = inverse of their product |
| Without noise | the qubit always returns to \|0⟩ |
| With noise | P(0) = A pᵐ + B; error per Clifford r = (1 − p)(d − 1)/d = (1 − p)/2 |
| Noise model | depolarising, strength λ = 0.02, after every Clifford: P(0) = ½ + ½(1 − λ)^(m+1), so r = λ/2 = 0.01 |

Random sequences turn any kind of gate noise into an average depolarising decay, so RB gives one number, independent of state preparation and readout errors (those only change A and B).

| m | 1 | 10 | 25 | 50 | 100 |
|---|---|---|---|---|---|
| P(0), 5 sequences each | 0.980 | 0.900 | 0.796 | 0.678 | 0.565 |

Fit: p = 0.980, r = 0.0100, as set.

## Expected output
```

   ┌───┐┌───┐┌───┐ ░ ┌───┐ ░ ┌───┐┌───┐┌───┐┌───┐ ░ ┌───┐┌───┐┌───┐ ░ ┌───┐┌───┐┌───┐┌───┐ ░ ┌───┐┌───┐┌───┐ ░ 
q: ┤ S ├┤ S ├┤ S ├─░─┤ H ├─░─┤ H ├┤ S ├┤ H ├┤ S ├─░─┤ S ├┤ H ├┤ S ├─░─┤ S ├┤ H ├┤ S ├┤ S ├─░─┤ H ├┤ S ├┤ S ├─░─
   └───┘└───┘└───┘ ░ └───┘ ░ └───┘└───┘└───┘└───┘ ░ └───┘└───┘└───┘ ░ └───┘└───┘└───┘└───┘ ░ └───┘└───┘└───┘ ░ 
noise-free survival, m = 100: 1.0
m   | P(0) simulated | model 1/2 + 1/2 (1 - LAM)^(m+1)
  1 | 0.98020        | 0.98020
  2 | 0.97060        | 0.97060
  5 | 0.94292        | 0.94292
 10 | 0.90037        | 0.90037
 25 | 0.79570        | 0.79570
 50 | 0.67844        | 0.67844
100 | 0.56498        | 0.56498
fit: A = 0.490, p = 0.9800, B = 0.500 -> error per Clifford r = 0.0100 (set: LAM/2 = 0.01)

```

## Run it
```
python levels/L7_noise_hardware/L7_11_randomised_benchmarking/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc04vj5s2omc7388orpg`, physical qubit 0, 30 circuits × 1024 shots (6 lengths × 5 random sequences, up to 1500 Cliffords). Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_11_hardware.py`.

| m | 1 | 100 | 300 | 600 | 1000 | 1500 |
|---|---|---|---|---|---|---|
| P(0), 5 sequences | 0.993 | 0.978 | 0.960 | 0.892 | 0.848 | 0.706 |

| | Value |
|---|---|
| error per Clifford (floor fixed at ½) | 2.7e-04 |
| error per Clifford (free fit, floor hits 0.3) | 1.7e-04 |
| sx gates per Clifford on the device | 0.66 |
| error per sx gate, ours | 4.1e-04 |
| error per sx gate, IBM calibration | 2.2e-04 |

The real qubit is so good that P(0) is still 0.71 after 1500 Cliffords, so the floor B cannot be fitted reliably; fixing it at ½ (the one-qubit value) is the standard fallback. Both estimates agree with IBM's own calibration within a factor of about 2. Many Cliffords are pure Z rotations, which IBM does in software (virtual rz, no error), so there are only 0.66 sx gates per Clifford.

```
python levels/L7_noise_hardware/L7_11_randomised_benchmarking/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Noisy simulation | `DensityMatrix.evolve(Kraus(...))` | `default.mixed` + `qml.QubitChannel` | `DensityMatrixSimulator` + `cirq.KrausChannel` |
| Product for the recovery | `Operator @ Operator` | `qml.matrix` | `cirq.unitary` |
| Built-in RB | `qiskit-experiments` `StandardRB` (separate package, not used) | none | `cirq.experiments.single_qubit_randomized_benchmarking` (not used) |

## Buggy variant
`buggy/*_inverse_order_reversed.py`: the recovery is computed from C1 C2 … Cm instead of Cm … C1.

| Test | Catches the bug? |
|---|---|
| noise-free sequences of length 1 return to \|0⟩ | **no**: one Clifford has no order |
| P(0) is a probability | **no** |
| noise-free sequences of length 5 return to \|0⟩ | **yes** |
| curve matches the model | **yes** |

**Testing lesson:** a test with a single element cannot catch an ordering mistake. Use at least two non-commuting elements.

## Exercise
Set λ = 0.05. Predict first: p, r, and P(0) at m = 25.

## What I learned
- Measure the average error per gate with random Clifford sequences that should undo themselves.
- Bug to watch for: the recovery is computed from C1 C2 … Cm instead of Cm … C1.
- Testing: a test with a single element cannot catch an ordering mistake. Use at least two non-commuting elements.
- On IBM hardware the error per Clifford was about 2.7e-4, within a factor of 2 of IBM's calibration.
