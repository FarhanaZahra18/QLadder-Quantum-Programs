# L7-02 · Noise channels

| | |
|---|---|
| Level | L7 Noise & hardware · 7.1 Noise |
| Concept | Bit flip, phase flip and depolarising noise as Kraus operators; error rate |
| Qubits | 1 |
| Prerequisites | L7-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A noise channel maps ρ → Σₖ Kₖ ρ Kₖ†. The Kraus operators must satisfy **Σₖ Kₖ†Kₖ = I**, so the outcome probabilities still add up to 1 (Tr ρ stays 1).

| Channel | Kraus operators | Effect on the Bloch vector (x, y, z) |
|---|---|---|
| bit flip | √(1−p)·I, √p·X | y, z × (1 − 2p) |
| phase flip | √(1−p)·I, √p·Z | x, y × (1 − 2p) |
| depolarising | √(1−p)·I, √(p/3)·X, √(p/3)·Y, √(p/3)·Z | all × (1 − 4p/3) |

Error rate: after bit flip on \|0⟩, P(read 1) = p.

Each framework applies the same hand-written Kraus operators and compares them with its own built-in channel.

| Convention | Meaning of the parameter |
|---|---|
| here, PennyLane `DepolarizingChannel(p)`, Cirq `depolarize(p)` | p/3 for each of X, Y, Z |
| Qiskit Aer `depolarizing_error(λ)` | (1 − λ)·ρ + λ·I/2, so λ = 4p/3 |

## Expected output
```

channel      | p    | sum K^dag K = I | Tr(rho) | Bloch of 'generic' after | matches Aer built-in
bit_flip     | 0.10 | True            | 1.000   | [0.682 0.459 0.363]      | True
bit_flip     | 0.25 | True            | 1.000   | [0.682 0.287 0.227]      | True
bit_flip     | 0.50 | True            | 1.000   | [0.682 0.    0.   ]      | True
phase_flip   | 0.10 | True            | 1.000   | [0.545 0.459 0.454]      | True
phase_flip   | 0.25 | True            | 1.000   | [0.341 0.287 0.454]      | True
phase_flip   | 0.50 | True            | 1.000   | [0.    0.    0.454]      | True
depolarising | 0.10 | True            | 1.000   | [0.591 0.498 0.393]      | True
depolarising | 0.25 | True            | 1.000   | [0.454 0.383 0.302]      | True
depolarising | 0.50 | True            | 1.000   | [0.227 0.191 0.151]      | True
Bloch of 'generic' before: [0.682 0.574 0.454]
error rate (bit flip on |0>, read 1): {0.0: 0.0, 0.1: 0.1, 0.25: 0.25, 0.5: 0.5}

```

## Run it
```
python levels/L7_noise_hardware/L7_02_noise_channels/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 12 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_02_hardware.py`.

| Channel | Bloch vector from real runs | Model: shrink factors × measured 'before' |
|---|---|---|
| before (no channel) | (0.66, 0.55, 0.43) | (0.68, 0.57, 0.45) ideal |
| bit_flip, p = 0.25 | (0.66, 0.27, 0.21) | (0.66, 0.27, 0.21) |
| phase_flip, p = 0.25 | (0.33, 0.26, 0.43) | (0.33, 0.27, 0.43) |
| depolarising, p = 0.25 | (0.43, 0.36, 0.29) | (0.44, 0.37, 0.28) |

Each channel = real runs with I, X, Y or Z applied, mixed with the channel's probabilities.

```
python levels/L7_noise_hardware/L7_02_noise_channels/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Apply Kraus operators | `DensityMatrix(rho).evolve(Kraus(K))` | `qml.QubitChannel(K, wires=0)` on `default.mixed` | `cirq.KrausChannel(K, validate=True)` on `DensityMatrixSimulator` |
| Built-in channels | Aer `pauli_error`, `depolarizing_error` | `qml.BitFlip`, `qml.PhaseFlip`, `qml.DepolarizingChannel` | `cirq.bit_flip`, `cirq.phase_flip`, `cirq.depolarize` |
| Checks Σ K†K = I? | **no** (call `Kraus(K).is_cptp()` yourself) | **yes**, always | only with `validate=True` (default is off) |

## Buggy variant
`buggy/*_probabilities_not_summing_to_one.py`: depolarising gives each Pauli probability p instead of p/3, so the probabilities add up to 1 + 2p.

| Test | Catches the bug? |
|---|---|
| p = 0 | **no** |
| bit flip, phase flip, error rate | **no**: not affected |
| direction of the Bloch vector | **no**: unchanged |
| Tr(ρ) = 1 (Qiskit) | **yes**: 1.5 at p = 0.25 |
| framework validation (PennyLane, Cirq with `validate=True`) | **yes**: raises "not trace preserving" / "not CPTP" |

**Testing lesson:** check Σ K†K = I (or Tr ρ = 1) for every channel you write. Some frameworks check for you; Qiskit's `evolve` does not.

## Exercise
Apply phase flip with p = 0.5 to \|+⟩. Predict the Bloch vector first. Is the result the same as depolarising with p = 0.75?

## What I learned
- Bit flip, phase flip and depolarising noise as Kraus operators; error rate.
- Bug to watch for: depolarising gives each Pauli probability p instead of p/3, so the probabilities add up to 1 + 2p.
- Testing: check Σ K†K = I (or Tr ρ = 1) for every channel you write. Some frameworks check for you; Qiskit's `evolve` does not.
- On IBM hardware each channel, built as a mix of real I/X/Y/Z runs, matched its predicted shrink factors.
