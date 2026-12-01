# L9-12 · Ramsey interferometry

| | |
|---|---|
| Level | L9 Quantum information tools · 9.5 Metrology |
| Concept | Sense a frequency shift as a phase that grows with time, and measure T2 on the way |
| Qubits | 1 |
| Prerequisites | L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
H, free evolution for time t (phase Δ·t plus dephasing), then one of two readouts:

| Readout | Gates | P(1) |
|---|---|---|
| cos quadrature | H | (1 − e^(−t/T2) cos Δt) / 2 |
| sin quadrature | S†, H | (1 − e^(−t/T2) sin Δt) / 2 |

From both: phase = atan2(y, x) = Δt (unwrapped, sign included) and contrast √(x² + y²) = e^(−t/T2). Line fits give Δ and T2.

| Data (25 times, 0–12 µs) | Δ (true 0.8 rad/µs) | T2 (true 6 µs) |
|---|---|---|
| exact | 0.8000 | 6.000 |
| 400 shots per point | 0.81 | 6.3 |

With N runs the phase error is about 1/√N (standard quantum limit); L9-13 beats it with entanglement.

## Expected output
```

        ┌───┐┌─────────┐ ░ ┌─────┐┌───┐ ░ ┌─┐
     q: ┤ H ├┤ Rz(1.6) ├─░─┤ Sdg ├┤ H ├─░─┤M├
        └───┘└─────────┘ ░ └─────┘└───┘ ░ └╥┘
meas: 1/═══════════════════════════════════╩═
                                           0 
 t (us)  P1 cos  P1 sin
    0.0  0.0000  0.5000
    1.5  0.3589  0.1371
    3.0  0.7236  0.2952
    4.5  0.7118  0.6045
    6.0  0.4839  0.6832
    7.5  0.3625  0.5400
    9.0  0.4321  0.4115
   10.5  0.5451  0.4257
   12.0  0.5666  0.5118
exact data:      DELTA = +0.8000 rad/us (true +0.8), T2 = 6.000 us (true 6.0)
400 shots/point: DELTA = +0.8118 rad/us, T2 = 6.289 us
negative detuning -0.5 -> estimate -0.5000

```

## Run it
```
python levels/L9_quantum_information_tools/L9_12_ramsey_interferometry/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Dephasing | `Kraus` phase damping on a `DensityMatrix` | `qml.PhaseDamping(λ)` on `default.mixed` | `cirq.phase_damp(λ)` |
| sin readout | `sdg`, `h` | `qml.adjoint(qml.S)`, `qml.Hadamard` | `cirq.S**-1`, `cirq.H` |

Phase damping λ = 1 − e^(−2t/T2) makes the coherence √(1 − λ) = e^(−t/T2).

## Buggy variant
`buggy/*_wrong_readout_angle.py`: the sin readout uses S instead of S†, so it measures −sin Δt.

| Test | Catches the bug? |
|---|---|
| cos fringe | **no** |
| \|Δ\| and T2 | **no** |
| Δ = 0 | **no** |
| sign of Δ (also for Δ = −0.5) | **yes**: always flipped |
| sin fringe against the formula | **yes** |

**Testing lesson:** test a sensing protocol on a known signal of each sign. A wrong rotation direction keeps every magnitude right.

## Exercise
With 400 shots per point, would you rather measure 25 times between 0 and 12 µs, or 25 times between 0 and 30 µs? Predict which gives the smaller error in Δ, then try both.

## What I learned
- Sense a frequency shift as a phase that grows with time, and measure T2 on the way.
- Bug to watch for: the sin readout uses S instead of S†, so it measures −sin Δt.
- Testing: test a sensing protocol on a known signal of each sign. A wrong rotation direction keeps every magnitude right.
