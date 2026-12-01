# L3-05 · Swap test

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | Measure how similar two states are without learning them |
| Qubits | 3 (1 ancilla + 2 one-qubit states) |
| Prerequisites | L2-04, L2-05, L1-09 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Given two unknown states \|a⟩ and \|b⟩, the swap test estimates their **overlap** \|⟨a\|b⟩\|² (1 = identical, 0 = orthogonal).

| Step | Gate |
|---|---|
| 1 | H on ancilla |
| 2 | controlled-SWAP (ancilla controls, swaps a and b) |
| 3 | H on ancilla |
| 4 | measure ancilla |

**P(ancilla = 0) = (1 + \|⟨a\|b⟩\|²) / 2**, so overlap = 2·P(0) − 1.

| Pair | \|⟨a\|b⟩\|² | P(0) |
|---|---|---|
| identical | 1 | 1 |
| \|0⟩ vs \|+⟩ | 0.5 | 0.75 |
| orthogonal | 0 | 0.5 |

The final H makes the two branches (swapped / not swapped) **interfere** (L1-09). States are made as RY(θ) then P(φ).

**Why it matters:** quantum kernels and quantum machine learning (L6) use it to compare data encoded as states. It also tests whether two copies of a state are equal.

## Expected output
```

                            ░ ┌───┐   ┌───┐
q_0: ───────────────────────░─┤ H ├─■─┤ H ├
      ┌───────┐  ┌────────┐ ░ └───┘ │ └───┘
q_1: ─┤ Ry(1) ├──┤ P(0.5) ├─░───────X──────
     ┌┴───────┴┐┌┴────────┤ ░       │      
q_2: ┤ Ry(2.1) ├┤ P(-0.4) ├─░───────X──────
     └─────────┘└─────────┘ ░              
c: 1/══════════════════════════════════════
                                           
pair            | |<a|b>|^2 | P(0) exact | estimate (4000 shots)
identical       |     1.000 |      1.000 | 1.000
orthogonal 0,1  |     0.000 |      0.500 | 0.012
|0> vs |+>      |     0.500 |      0.750 | 0.493
|+> vs |->      |     0.000 |      0.500 | 0.012
random          |     0.122 |      0.561 | 0.131

```
Estimates differ from the exact value by shot noise, about ±0.016 at 4000 shots.

## Run it
```
python levels/L3_circuit_techniques/L3_05_swap_test/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| controlled-SWAP | `qc.cswap(0, 1, 2)` | `qml.CSWAP(wires=[0, 1, 2])` | `cirq.CSWAP(q0, q1, q2)` |
| Phase P(φ) | `qc.p(phi, q)` | `qml.PhaseShift(phi, wires=q)` | `cirq.ZPowGate(exponent=phi/pi)` |
| Seeded shots | `StatevectorSampler(seed=42)` | `default.qubit(seed=42)` + `@qml.set_shots` | `cirq.Simulator(seed=42)` |

With seed 42, Qiskit and PennyLane give identical estimates; Cirq's differ but stay within the noise band.

## Buggy variant
`buggy/*_missing_final_h.py`: the final H on the ancilla is forgotten. Without it the branches never interfere, so **P(0) = 0.5 for every pair** and the overlap always reads ~0.

| Test pair | Catches the bug? |
|---|---|
| orthogonal states (true P(0) = 0.5) | no |
| identical states (true P(0) = 1) | **yes** |
| \|0⟩ vs \|+⟩ (true P(0) = 0.75) | **yes** |

**Testing lesson:** if the correct answer happens to equal what the bug outputs, the test can't tell them apart. Include cases where the expected value is far from 0.5.

## Exercise
Swap-test two *two-qubit* states. How many controlled-SWAPs do you need?

## What I learned
- Measure how similar two states are without learning them.
- Bug to watch for: the final H on the ancilla is forgotten. Without it the branches never interfere, so P(0) = 0.5 for every pair and the overlap always reads ~0.
- Testing: if the correct answer happens to equal what the bug outputs, the test can't tell them apart. Include cases where the expected value is far from 0.5.
