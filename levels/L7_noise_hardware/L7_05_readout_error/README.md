# L7-05 · Readout error

| | |
|---|---|
| Level | L7 Noise & hardware · 7.1 Noise |
| Concept | Wrong measurement results, and how to undo them with a calibration matrix |
| Qubits | 2 |
| Prerequisites | L7-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Readout error per qubit | Value |
|---|---|
| P(read 1 \| true 0) | 0.02 |
| P(read 0 \| true 1) | 0.08 (usually larger on hardware: \|1⟩ can decay during the measurement) |

Modelled as a channel just before an ideal measurement:

K₀ = diag(√(1 − P01), √(1 − P10)),  K₁ = √P10·\|0⟩⟨1\|,  K₂ = √P01·\|1⟩⟨0\|

so p_noisy = (M ⊗ M)·p_ideal with M = [[1 − P01, P10], [P01, 1 − P10]].

| Mitigation step | Here |
|---|---|
| Calibrate | prepare \|00⟩, \|01⟩, \|10⟩, \|11⟩ and measure: each result is one column of A |
| Correct | p_mitigated = A⁻¹·p_noisy |

| State | Ideal | Measured | Mitigated |
|---|---|---|---|
| Bell (\|00⟩ + \|11⟩)/√2 | 0.5, 0, 0, 0.5 | 0.483, 0.047, 0.047, 0.423 | 0.5, 0, 0, 0.5 |

Exact probabilities are used here. With shot noise, A⁻¹ can give small negative "probabilities".

## Expected output
```

     ┌───┐     
q_0: ┤ H ├──■──
     └───┘┌─┴─┐
q_1: ─────┤ X ├
          └───┘
readout error per qubit: P(read 1 | 0) = 0.02, P(read 0 | 1) = 0.08
calibration matrix A (column = prepared 00, 01, 10, 11):
 [[0.9604 0.0784 0.0784 0.0064]
 [0.0196 0.9016 0.0016 0.0736]
 [0.0196 0.0016 0.9016 0.0736]
 [0.0004 0.0184 0.0184 0.8464]]
state | ideal                   | measured (noisy)               | mitigated
bell  | [0.5 0.  0.  0.5]       | [0.4834 0.0466 0.0466 0.4234]  | [0.5 0.  0.  0.5]
01    | [0. 1. 0. 0.]           | [0.0784 0.9016 0.0016 0.0184]  | [0. 1. 0. 0.]
ry    | [0.578 0.103 0.27  0.048] | [0.5846 0.1085 0.2589 0.048 ]  | [0.5779 0.1033 0.2705 0.0483]

```

## Run it
```
python levels/L7_noise_hardware/L7_05_readout_error/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 7 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_05_hardware.py`.

| Qubit | P(read 1 | 0) | P(read 0 | 1) |
|---|---|---|
| q0 | 0.010 | 0.014 |
| q1 | 0.000 | 0.019 |

| State | Distance from ideal, raw | After mitigation |
|---|---|---|
| bell | 0.024 | 0.009 |
| 01 | 0.033 | 0.002 |
| ry | 0.010 | 0.014 |

Mitigation fixes readout only. For the RY state, gate errors remain and mitigation does not help (it can even add shot noise).

```
python levels/L7_noise_hardware/L7_05_readout_error/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Readout channel | `rho.evolve(Kraus(K), qargs=[q])` | `qml.QubitChannel(K, wires=q)` on `default.mixed` | `cirq.KrausChannel(K, validate=True)` |
| Built-in readout noise | Aer `ReadoutError` (sampling only, not used) | `default.mixed(readout_prob=…)`: same probability both ways | `cirq.TensoredConfusionMatrices` for mitigation (not used) |

## Buggy variant
`buggy/*_flip_probs_swapped.py`: the model swaps the two flip probabilities (0 → 1 with 8 %, 1 → 0 with 2 %).

| Test | Catches the bug? |
|---|---|
| readout channel is valid | **no** |
| mitigated results equal the ideal ones | **no**: calibration measures whatever noise is really there |
| equal flip probabilities (5 % / 5 %) | **no**: the swap changes nothing |
| calibration matrix vs the device spec | **yes** |
| P(read 1) for a prepared \|0⟩ | **yes**: 8 % instead of 2 % |

**Testing lesson:** mitigation that "works perfectly" can hide a wrong noise model, because it corrects whatever it measured. Check the model itself against the specification.

## Exercise
Mitigate using the model matrix `common.confusion()` instead of the measured A. Then use the buggy model's measurements with the correct model matrix. Predict first: which combination fails?

## What I learned
- Wrong measurement results, and how to undo them with a calibration matrix.
- Bug to watch for: the model swaps the two flip probabilities (0 → 1 with 8 %, 1 → 0 with 2 %).
- Testing: mitigation that "works perfectly" can hide a wrong noise model, because it corrects whatever it measured. Check the model itself against the specification.
- On IBM hardware readout mitigation fixed readout error only; gate errors remained.
