# L4-05 · Grover search, 2 qubits

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.2 Search |
| Concept | Oracle marks the answer, diffusion amplifies it |
| Qubits | 2 |
| Prerequisites | L3-02, L2-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Find the single **marked** item w among N = 4.

| Approach | Queries |
|---|---|
| Classical | up to 3 guesses |
| Grover (N = 4) | **1** iteration, 100% |

| Step | Gates | Effect |
|---|---|---|
| Start | H H | equal superposition, each item 25% |
| Oracle | X where w has a 0, CZ, undo the X | flips the sign of \|w⟩ only (open controls, L3-02) |
| Diffusion | H H · X X · CZ · X X · H H | reflects every amplitude about the mean |

After the oracle, w's amplitude is −½ and the others are +½; the mean is ¼. Reflecting about the mean sends the others to 0 and w to 1. For N = 4 one iteration is exact. A second iteration **overshoots** back to 25% (L4-06 finds the best number of iterations).

## Expected output
```

     ┌───┐ ░               ░ ┌───┐┌───┐   ┌───┐┌───┐
q_0: ┤ H ├─░───────■───────░─┤ H ├┤ X ├─■─┤ X ├┤ H ├
     ├───┤ ░ ┌───┐ │ ┌───┐ ░ ├───┤├───┤ │ ├───┤├───┤
q_1: ┤ H ├─░─┤ X ├─■─┤ X ├─░─┤ H ├┤ X ├─■─┤ X ├┤ H ├
     └───┘ ░ └───┘   └───┘ ░ └───┘└───┘   └───┘└───┘
marked | P(success) after 0, 1, 2, 3 iterations | 1000 shots, 1 iteration
  00   | [0.25, 1.0, 0.25, 0.25]                  | {'00': 1000}
  01   | [0.25, 1.0, 0.25, 0.25]                  | {'01': 1000}
  10   | [0.25, 1.0, 0.25, 0.25]                  | {'10': 1000}
  11   | [0.25, 1.0, 0.25, 0.25]                  | {'11': 1000}

```

## Run it
```
python levels/L4_oracle_algorithms/L4_05_grover_2_qubits/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 4 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L4_05_hardware.py`.

| Marked | Most frequent result | P(marked) |
|---|---|---|
| 00 | 00 | 0.975 |
| 01 | 01 | 0.954 |
| 10 | 10 | 0.977 |
| 11 | 11 | 0.960 |

Ideal: P(marked) = 1 after one iteration.

```
python levels/L4_oracle_algorithms/L4_05_grover_2_qubits/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| CZ | `qc.cz(0, 1)` | `qml.CZ(wires=[0, 1])` | `cirq.CZ(q0, q1)` |
| Counts | keys reversed | `qml.counts()`; keys are NumPy strings, converted to `str` | built from `measurements` |
| Built-in diffusion | (none used) | `qml.GroverOperator` exists | (none used) |

## Buggy variant
`buggy/*_diffusion_missing_h.py`: the diffusion forgets its two H layers. It then reflects about \|00⟩ instead of about the mean, and nothing is amplified: **every outcome stays at 25%**.

| Test | Catches the bug? |
|---|---|
| "P(marked) ≥ 1/4" (at least as good as guessing) | no |
| "marked is the most likely outcome" with w = 00 | no: four-way tie, and `argmax` picks index 0 |
| "P(marked) = 1" for any w | **yes** |

**Equivalent mutant (from the original sheet idea, "diffusion sign wrong"):** using I − 2\|s⟩⟨s\| instead of 2\|s⟩⟨s\| − I only multiplies the state by −1, a global phase. No test can ever catch it, because it isn't a bug. `test_sign_flipped_diffusion_is_an_equivalent_mutant` checks this.

**Testing lesson:** weak thresholds and tie-breaking can make a total failure look like success. Use the strongest oracle you know: here, the exact probability 1.

## Exercise
Mark \|01⟩ instead. Which X gates does the oracle need? Predict the circuit before running it.

## What I learned
- Oracle marks the answer, diffusion amplifies it.
- Bug to watch for: the diffusion forgets its two H layers. It then reflects about |00⟩ instead of about the mean, and nothing is amplified: every outcome stays at 25%.
- Testing: weak thresholds and tie-breaking can make a total failure look like success. Use the strongest oracle you know: here, the exact probability 1.
- On IBM hardware the marked item came out with P = 0.95-0.98 (ideal 1) for all four choices.
