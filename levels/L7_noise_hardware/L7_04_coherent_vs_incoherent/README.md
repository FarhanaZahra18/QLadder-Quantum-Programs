# L7-04 · Coherent vs incoherent errors

| | |
|---|---|
| Level | L7 Noise & hardware · 7.1 Noise |
| Concept | Systematic over-rotation vs random noise: same one-gate error, different growth |
| Qubits | 1 |
| Prerequisites | L7-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Apply X to \|0⟩ N times. After each X, an error acts:

| Error | Model | After N gates, 1 − F | Purity |
|---|---|---|---|
| coherent | RX(ε), a systematic over-rotation (unitary) | sin²(Nε/2) ≈ N²·p | stays 1 |
| incoherent | bit flip with probability p (random) | (1 − (1 − 2p)ᴺ)/2 ≈ N·p | falls |

ε is chosen so that **one** gate has the same error: sin²(ε/2) = p = 0.01, ε = 0.2003 rad.

| N | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| coherent 1 − F | 0.010 | 0.040 | 0.152 | 0.516 |
| incoherent 1 − F | 0.010 | 0.020 | 0.039 | 0.075 |

Coherent amplitudes add up, so the error grows quadratically. It can also undo itself: at N = 32, 32ε ≈ 2π and the error is back near 0.

**Classify** by the growth exponent: slope of log(1 − F) against log N for N = 1, 2, 4, 8. Above 1.5 means coherent (here 1.90); about 1 means incoherent (here 0.97).

## Expected output
```

   ┌───┐┌─────────────┐┌───┐┌─────────────┐┌───┐┌─────────────┐┌───┐»
q: ┤ X ├┤ Rx(0.20033) ├┤ X ├┤ Rx(0.20033) ├┤ X ├┤ Rx(0.20033) ├┤ X ├»
   └───┘└─────────────┘└───┘└─────────────┘└───┘└─────────────┘└───┘»
«   ┌─────────────┐
«q: ┤ Rx(0.20033) ├
«   └─────────────┘
p = 0.01, eps = 0.2003 rad (same one-gate error)
N  | coherent 1-F | purity | incoherent 1-F | purity
 1 | 0.0100       | 1.000  | 0.0100         | 0.980
 2 | 0.0396       | 1.000  | 0.0198         | 0.961
 4 | 0.1521       | 1.000  | 0.0388         | 0.925
 8 | 0.5159       | 1.000  | 0.0746         | 0.862
16 | 0.9990       | 1.000  | 0.1381         | 0.762
32 | 0.0041       | 1.000  | 0.2381         | 0.637
coherent: growth exponent 1.90 -> classified as coherent
incoherent: growth exponent 0.97 -> classified as incoherent

```

## Run it
```
python levels/L7_noise_hardware/L7_04_coherent_vs_incoherent/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 18 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_04_hardware.py`.

| N | Coherent excess infidelity | Incoherent excess infidelity | Device's own error |
|---|---|---|---|
| 1 | 0.008 | 0.010 | 0.013 |
| 2 | 0.035 | 0.019 | 0.012 |
| 4 | 0.144 | 0.038 | 0.014 |
| 8 | 0.463 | 0.072 | 0.012 |
| 16 | 0.961 | 0.132 | 0.021 |
| 32 | 0.000 | 0.219 | 0.040 |

Growth exponent (N = 1-8): coherent **1.96** (≈ 2), incoherent **0.96** (≈ 1).

The coherent error wraps around at N = 32 (sin² of a full turn), as in the model.

```
python levels/L7_noise_hardware/L7_04_coherent_vs_incoherent/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Coherent error | `rho.evolve(RXGate(ε))` | `qml.RX(ε)` | `cirq.rx(ε)` |
| Incoherent error | `rho.evolve(Kraus([...]))` | `qml.BitFlip(p)` | `cirq.bit_flip(p)` |
| Density-matrix simulation | `DensityMatrix` | `default.mixed` | `DensityMatrixSimulator` |

## Buggy variant
`buggy/*_coherent_error_labelled_random.py`: the over-rotation RX(ε) is modelled as a random bit flip with the same one-gate error sin²(ε/2), a common simplification of a coherent error.

| Test | Catches the bug? |
|---|---|
| one-gate error = 0.01 | **no**: identical |
| incoherent results | **no**: not affected |
| coherent 1 − F after 8 gates | **yes**: 0.075 instead of 0.516 |
| purity stays 1 | **yes**: falls to 0.86 |
| classification | **yes**: now says "incoherent" |

**Testing lesson:** a one-gate error rate can't tell coherent from incoherent errors. Test how the error grows over many repetitions.

## Exercise
Replace every second RX(ε) with RX(−ε). Predict first: what happens to the coherent error after N = 8 gates?

## What I learned
- Systematic over-rotation vs random noise: same one-gate error, different growth.
- Bug to watch for: the over-rotation RX(ε) is modelled as a random bit flip with the same one-gate error sin²(ε/2), a common simplification of a coherent error.
- Testing: a one-gate error rate can't tell coherent from incoherent errors. Test how the error grows over many repetitions.
- On IBM hardware coherent error grew like N² and random error like N (fitted exponents 1.96 and 0.96).
