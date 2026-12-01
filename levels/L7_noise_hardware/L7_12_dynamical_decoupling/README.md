# L7-12 · Dynamical decoupling

| | |
|---|---|
| Level | L7 Noise & hardware · 7.3 Devices & benchmarking |
| Concept | Protect idle qubits from slow noise by inserting X pulses that make the noise cancel itself |
| Qubits | 2 |
| Prerequisites | L7-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A Bell pair (\|00⟩ + \|11⟩)/√2 waits for time t. Each qubit has a constant but unknown frequency offset δ (different in every run, Gaussian spread σ = 2π × 10 kHz), so idling adds RZ(δ t) to each qubit.

| | Sequence | Bell fidelity, averaged over the noise |
|---|---|---|
| No DD | wait t | (1 + exp(−σ²t²)) / 2 |
| CPMG-2 DD | wait t/4 · X X · wait t/2 · X X · wait t/4 | 1 |

The X pulses swap \|00⟩ and \|11⟩ for the middle half, so the phase gathered there cancels the phase of the two outer quarters. This works for any constant offset, but not for noise that changes faster than the pulse spacing.

| t (µs) | 0 | 5 | 10 | 15 | 20 | 30 |
|---|---|---|---|---|---|---|
| no DD | 1.000 | 0.953 | 0.837 | 0.706 | 0.603 | 0.514 |
| CPMG-2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

The noise average uses Gauss–Hermite quadrature (7 points per qubit), which matches the formula to 10⁻⁴.

## Expected output
```

     ┌───┐      ┌──────────┐┌───┐┌─────────┐ ┌───┐ ┌──────────┐     ┌───┐
q_0: ┤ H ├──■───┤ Rz(0.25) ├┤ X ├┤ Rz(0.5) ├─┤ X ├─┤ Rz(0.25) ├──■──┤ H ├
     └───┘┌─┴─┐┌┴──────────┤├───┤├─────────┴┐├───┤┌┴──────────┤┌─┴─┐└───┘
q_1: ─────┤ X ├┤ Rz(-0.15) ├┤ X ├┤ Rz(-0.3) ├┤ X ├┤ Rz(-0.15) ├┤ X ├─────
          └───┘└───────────┘└───┘└──────────┘└───┘└───────────┘└───┘     
t (us) | no DD   | model   | CPMG-2 DD
     0 | 1.0000  | 1.0000  | 1.0000
     5 | 0.9530  | 0.9530  | 1.0000
    10 | 0.8369  | 0.8369  | 1.0000
    15 | 0.7057  | 0.7057  | 1.0000
    20 | 0.6031  | 0.6031  | 1.0000
    30 | 0.5143  | 0.5143  | 1.0000

```

## Run it
```
python levels/L7_noise_hardware/L7_12_dynamical_decoupling/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc059vls2omc7388pgp0`, physical qubits [0, 1], 10 circuits × 1024 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_12_hardware.py`.

| wait (µs) | 0 | 25 | 50 | 100 | 200 |
|---|---|---|---|---|---|
| Bell fidelity, no DD | 0.987 | 0.156 | 0.495 | 0.442 | 0.428 |
| Bell fidelity, CPMG-2 | 0.988 | 0.595 | 0.354 | 0.370 | 0.293 |

**Finer scan** (`hardware_scan.py`, job `dc05s2qnj2vs73ddgoc0`, same qubits, every 5 µs, 42 circuits × 1024 shots; table shows every 10 µs, all points in `hardware_scan_counts.json`):

| wait (µs) | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no DD | 0.99 | 0.42 | 0.22 | 0.28 | 0.30 | 0.44 | 0.45 | 0.36 | 0.37 | 0.41 | 0.41 |
| CPMG-2 | 0.99 | 0.80 | 0.61 | 0.48 | 0.34 | 0.25 | 0.24 | 0.28 | 0.29 | 0.29 | 0.29 |

| Fit c + a·exp(−t/τ)·cos(2πft + φ) | f (kHz) | τ (µs) | rms error |
|---|---|---|---|
| no DD | 15.2 | 20 | 0.036 |
| CPMG-2 | 7.0 | 34 | 0.018 |

Without DD the fidelity falls to 0.22 by 20 µs and comes back to 0.50 at 55 µs: the Bell phase turns (about 15 kHz) while it also fades. With DD the first 30 µs are much better (0.80 instead of 0.42 at 10 µs, 0.61 instead of 0.22 at 20 µs): the fast turning is cancelled, as in the simulation. What remains is a slower decay with a weaker turn (about 7 kHz). That fits a ZZ interaction between the two qubits, which X on both qubits cannot cancel, plus T1 decay. The first run and the scan, taken about 45 minutes apart, differ at the same wait time (0.16 and 0.25 at 25 µs): real devices drift.

```
python levels/L7_noise_hardware/L7_12_dynamical_decoupling/hardware.py
python levels/L7_noise_hardware/L7_12_dynamical_decoupling/hardware_scan.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Here | pulses written by hand, `Statevector` | pulses by hand, `default.qubit` | pulses by hand, `cirq.Simulator` |
| Built-in DD | `PadDynamicalDecoupling` transpiler pass; IBM Runtime option `dynamical_decoupling` (not used) | none | none |

## Buggy variant
`buggy/*_pulses_on_one_qubit.py`: the X pulses are applied to q0 only.

| Test | Catches the bug? |
|---|---|
| only q0 is noisy | **no**: the pulsed qubit's noise is cancelled |
| DD is better than no DD | **no**: one qubit's noise is still removed |
| no noise at all | **no** |
| both qubits noisy: fidelity = 1 | **yes**: it follows (1 + exp(−σ²t²/2)) / 2 instead |

**Testing lesson:** put noise on every qubit in a test. Noise on one qubit only checks half of the protection.

## Exercise
Make the offsets change halfway through the wait (new δ for the second half). Predict first: does CPMG-2 still give fidelity 1?

## What I learned
- Protect idle qubits from slow noise by inserting X pulses that make the noise cancel itself.
- Bug to watch for: the X pulses are applied to q0 only.
- Testing: put noise on every qubit in a test. Noise on one qubit only checks half of the protection.
- On IBM hardware the CPMG-2 sequence kept the Bell state better at short waits; the idle phase drift (~15 kHz) mattered as much as decay.
