# L7-14 · Quantum Volume

| | |
|---|---|
| Level | L7 Noise & hardware · 7.3 Devices & benchmarking |
| Concept | One-number device benchmark: the largest square random circuit the device runs reliably |
| Qubits | 2–4 |
| Prerequisites | L7-13 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Part | Here |
|---|---|
| Model circuit, width n | n layers; each layer shuffles the qubits (random permutation), pairs them and applies a Haar-random two-qubit unitary to each pair |
| Heavy outputs | bitstrings whose ideal probability is above the median |
| Heavy-output probability (HOP) | ideal about 0.85 for large n, pure noise 0.5 |
| Pass rule | mean HOP over 100 circuits − 2 standard errors > 2/3 |
| Quantum Volume | 2ⁿ for the largest n where every width up to n passes |
| Noise model | depolarising, strength 0.1 after every two-qubit block; n·⌊n/2⌋ blocks |

| Width | Blocks | HOP (noise model) | ± 2σ | Result |
|---|---|---|---|---|
| 2 | 2 | 0.737 | 0.015 | pass |
| 3 | 3 | 0.760 | 0.013 | pass |
| 4 | 8 | 0.646 | 0.004 | fail |

QV = 2³ = 8. Width 4 fails because its number of blocks jumps from 3 to 8.

## Expected output
```

                 ┌──────────┐┌──────────┐┌──────────┐            ┌──────────┐
q_0: ────────────┤0         ├┤0         ├┤1         ├────────────┤1         ├
     ┌──────────┐│          ││  Unitary ││  Unitary │┌──────────┐│          │
q_1: ┤0         ├┤          ├┤1         ├┤0         ├┤0         ├┤          ├
     │  Unitary ││  Unitary │├──────────┤├──────────┤│  Unitary ││  Unitary │
q_2: ┤1         ├┤          ├┤0         ├┤0         ├┤1         ├┤          ├
     └──────────┘│          ││  Unitary ││  Unitary │└──────────┘│          │
q_3: ────────────┤1         ├┤1         ├┤1         ├────────────┤0         ├
                 └──────────┘└──────────┘└──────────┘            └──────────┘
ideal HOP (no noise): {2: 0.792, 3: 0.857, 4: 0.838}
noise: depolarising 0.1 per two-qubit block
  width 2: 2 blocks, HOP 0.737 +- 0.015 (2 sigma) -> pass
  width 3: 3 blocks, HOP 0.760 +- 0.013 (2 sigma) -> pass
  width 4: 8 blocks, HOP 0.646 +- 0.004 (2 sigma) -> fail
Quantum Volume: 8

```

## Run it
```
python levels/L7_noise_hardware/L7_14_quantum_volume/qiskit_impl.py
```

## Real hardware
Run on **ibm_marrakesh** (IBM Heron r2; the least busy device at the time) on 2026-11-20, job `dc06ttdhdvas73bj25l0`, 300 circuits × 100 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_14_hardware.py`.

| Width | CZ gates per circuit (compiled) | Mean HOP | ± 2σ | Result |
|---|---|---|---|---|
| 2 | 6.0 | 0.771 | 0.018 | pass |
| 3 | 9.6 | 0.824 | 0.021 | pass |
| 4 | 30.5 | 0.768 | 0.015 | pass |

**Quantum Volume ≥ 16** (the largest width tested here, 4, passes). The real device does much better than the toy noise model: even width 4, with about 31 CZ gates, keeps HOP at 0.77, well above 2/3. Width 2 scores lower than width 3 even ideally (0.79 vs 0.86), because with 4 outcomes the heavy set has only 2 bitstrings. This is not IBM's official QV figure for the device: that needs larger widths and IBM's own procedure.

```
python levels/L7_noise_hardware/L7_14_quantum_volume/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Two-qubit unitary | `UnitaryGate(u)` on `[b, a]` (Qiskit's first qubit is the least significant) | `qml.QubitUnitary(u, wires=[a, b])` | `cirq.MatrixGate(u).on(qa, qb)` |
| Built-in | `qiskit.circuit.library.QuantumVolume`; full protocol in `qiskit-experiments` (not used) | none | `cirq.contrib.quantum_volume` (not used) |

## Buggy variant
`buggy/*_permutation_ignored.py`: the permutation is ignored, so every layer pairs 0-1 and 2-3.

| Test | Catches the bug? |
|---|---|
| width 2 passes | **no**: with 2 qubits there is only one pair |
| heavy-output statistics look normal | **no**: the circuits are still random |
| every qubit is used (width 3) | **yes**: qubit 2 never leaves \|0⟩ |
| halves are entangled (width 4) | **yes**: the output is a product of two independent halves |

**Testing lesson:** a statistical score can look perfect while the circuit structure is wrong. Check the structure directly (which qubits interact).

## Exercise
Set the noise to 0.05 per block. Predict first: which widths pass, and what is QV?

## What I learned
- One-number device benchmark: the largest square random circuit the device runs reliably.
- Bug to watch for: the permutation is ignored, so every layer pairs 0-1 and 2-3.
- Testing: a statistical score can look perfect while the circuit structure is wrong. Check the structure directly (which qubits interact).
- On IBM hardware widths 2-4 all passed (Quantum Volume ≥ 16 in this test), even with about 31 CZs at width 4.
