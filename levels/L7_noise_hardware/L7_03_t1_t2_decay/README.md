# L7-03 · T1 and T2 decay

| | |
|---|---|
| Level | L7 Noise & hardware · 7.1 Noise |
| Concept | Amplitude damping (T1) and phase damping (T2); measuring both |
| Qubits | 1 |
| Prerequisites | L7-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A qubit left idle for time t loses energy and phase:

| | Decays as | Caused by |
|---|---|---|
| population of \|1⟩ | exp(−t/T1) | amplitude damping, γ = 1 − exp(−t/T1) |
| coherence ρ₀₁ | exp(−t/T2) | amplitude damping **and** extra phase damping λ |

Amplitude damping already shrinks the coherence by exp(−t/2T1), so phase damping only adds the rest:

λ = 1 − exp(−2t/T2 + t/T1),  which needs **T2 ≤ 2·T1**. The code rejects T2 > 2·T1, as Aer does.

| Experiment | Circuit | Reads |
|---|---|---|
| T1 | X, wait t, measure | P(1) = exp(−t/T1) |
| Ramsey (T2) | H, wait t, H, measure | P(0) = (1 + exp(−t/T2))/2 |

T1 = 50 µs, T2 = 30 µs; t = 0 to 100 µs. Straight-line fits of ln P(1) and ln(2·P(0) − 1) recover both times.

## Expected output
```

   ┌───┐┌─────────────────┐┌───┐
q: ┤ H ├┤ Delay(20.0[us]) ├┤ H ├
   └───┘└─────────────────┘└───┘
set T1 = 50.0 us, T2 = 30.0 us
t (us) | T1 exp: P(1) | Ramsey: P(0) | classical P(1), P(0)
     0 | 1.0000       | 1.0000       | 1.0000, 1.0000
    20 | 0.6703       | 0.7567       | 0.6703, 0.7567
    40 | 0.4493       | 0.6318       | 0.4493, 0.6318
    60 | 0.3012       | 0.5677       | 0.3012, 0.5677
    80 | 0.2019       | 0.5347       | 0.2019, 0.5347
   100 | 0.1353       | 0.5178       | 0.1353, 0.5178
fitted T1 = 50.00 us, T2 = 30.00 us
matches Aer thermal_relaxation_error at t = 20 us: True
T1 = 50, T2 = 120: T2 > 2 T1 is unphysical

```

## Run it
```
python levels/L7_noise_hardware/L7_03_t1_t2_decay/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 14 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_03_hardware.py`.

| Wait (µs) | T1 experiment P(1) | Echo P(0) |
|---|---|---|
| 0 | 0.985 | 0.984 |
| 25 | 0.550 | 0.697 |
| 50 | 0.553 | 0.728 |
| 100 | 0.367 | 0.746 |
| 200 | 0.189 | 0.638 |
| 300 | 0.111 | 0.590 |
| 400 | 0.061 | 0.548 |

|  | Fitted here | IBM calibration |
|---|---|---|
| T1 (µs) | 155 | 220 |
| T2 (µs) | 214 | 287 |

Physical qubit 0. Real qubits drift: the fit and IBM's calibration (made at another time) agree only roughly, and the early points scatter more than the model predicts.

```
python levels/L7_noise_hardware/L7_03_t1_t2_decay/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Hand-written Kraus | `DensityMatrix.evolve(Kraus(K))` | `qml.QubitChannel(K)` | `cirq.KrausChannel(K, validate=True)` |
| Built-in check | Aer `thermal_relaxation_error(T1, T2, t)` | `qml.ThermalRelaxationError(0, T1, T2, t)` | `cirq.amplitude_damp(γ)` + `cirq.phase_damp(λ)` |
| T2 > 2·T1 | Aer raises `NoiseError` | | |
| Idle in a circuit | `qc.delay(20, 0, unit="us")` (drawn, but needs a noise model to do anything) | | |

## Buggy variant
`buggy/*_dephasing_ignores_t1.py`: λ is computed from T2 alone, forgetting the dephasing that amplitude damping already causes.

| Test | Catches the bug? |
|---|---|
| T1 experiment and fitted T1 | **no**: 50.00 µs |
| very long T1 (no amplitude damping) | **no**: fitted T2 = 30.00 µs |
| channel is valid (Σ K†K = I) | **no** |
| fitted T2 with T1 = 50 µs | **yes**: 23.08 µs = 1/(1/T2 + 1/2T1) |
| comparison with the built-in channels | **yes** |

**Testing lesson:** a model that is right when one effect is switched off can still combine effects wrongly. Test with both effects on, against a trusted reference.

## Exercise
Set T2 = 2·T1 = 100 µs. Predict first: what is λ? What does that mean physically?

## What I learned
- Amplitude damping (T1) and phase damping (T2); measuring both.
- Bug to watch for: λ is computed from T2 alone, forgetting the dephasing that amplitude damping already causes.
- Testing: a model that is right when one effect is switched off can still combine effects wrongly. Test with both effects on, against a trusted reference.
- On IBM hardware the fitted T1 and T2 (155 and 214 µs) agreed only roughly with IBM's calibration: real qubits drift.
