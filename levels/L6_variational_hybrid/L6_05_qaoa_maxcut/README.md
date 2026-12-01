# L6-05 · QAOA for MaxCut

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.2 Optimisation |
| Concept | Alternate a cost Hamiltonian and a mixer Hamiltonian, then optimise the angles |
| Qubits | 4 |
| Prerequisites | L6-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**MaxCut:** split the nodes into two sets so that as many edges as possible cross between them.

Graph: 4 nodes, edges 0-1, 1-2, 2-3, 3-0 and the diagonal 0-2. Max cut = **4**, by {0, 2} \| {1, 3} (bitstrings 0101 and 1010).

| Layer | Gates | Meaning |
|---|---|---|
| Start | H on every qubit | \|+⟩^4: every cut equally likely |
| Cost U_C(γ) | RZZ(2γ) on every edge | exp(−iγ Σ ZᵢZⱼ): a phase depending on the cut |
| Mixer U_B(β) | RX(2β) on every qubit | exp(−iβ Σ Xₖ): turns phases into probability changes |

p layers means p × (cost, mixer). The angles are optimised by gradient ascent on the expected cut ⟨C⟩ = Σ (1 − ⟨ZᵢZⱼ⟩)/2.

| | ⟨C⟩ | Ratio ⟨C⟩/4 | P(optimal cut) |
|---|---|---|---|
| random guessing | 2.5 | 0.625 | 0.125 |
| QAOA p = 1 | 3.148 | 0.787 | 0.350 |
| QAOA p = 2 | 3.326 | 0.831 | 0.421 |

0101 and 1010 always have equal probability (flipping every bit gives the same cut), so the "most likely" bitstring is a tie, broken alphabetically.

## Expected output
```

     ┌───┐                                                      ┌──────────┐                                                      ┌──────────┐
q_0: ┤ H ├─■───────────────────────────────■──────────■─────────┤ Rx(-0.4) ├─■───────────────────────────────■──────────■─────────┤ Rx(-0.4) ├
     ├───┤ │ZZ(0.4)           ┌──────────┐ │          │         └──────────┘ │ZZ(0.8)           ┌──────────┐ │          │         └──────────┘
q_1: ┤ H ├─■─────────■────────┤ Rx(-0.4) ├─┼──────────┼──────────────────────■─────────■────────┤ Rx(-0.4) ├─┼──────────┼─────────────────────
     ├───┤           │ZZ(0.4) └──────────┘ │          │ZZ(0.4)  ┌──────────┐           │ZZ(0.8) └──────────┘ │          │ZZ(0.8)  ┌──────────┐
q_2: ┤ H ├───────────■──────────■──────────┼──────────■─────────┤ Rx(-0.4) ├───────────■──────────■──────────┼──────────■─────────┤ Rx(-0.4) ├
     ├───┤                      │ZZ(0.4)   │ZZ(0.4) ┌──────────┐└──────────┘                      │ZZ(0.8)   │ZZ(0.8) ┌──────────┐└──────────┘
q_3: ┤ H ├──────────────────────■──────────■────────┤ Rx(-0.4) ├──────────────────────────────────■──────────■────────┤ Rx(-0.4) ├────────────
     └───┘                                          └──────────┘                                                      └──────────┘            
edges [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)] | max cut 4 by ['0101', '1010']
random guessing: expected cut 2.5
p = 1: angles [ 0.35  -0.374] | <C> = 3.1483 | ratio 0.7871 | P(optimal cut) = 0.3497 | most likely 0101 (cut 4)
p = 2: angles [ 0.18  -0.329  0.55  -0.256] | <C> = 3.3259 | ratio 0.8315 | P(optimal cut) = 0.4206 | most likely 0101 (cut 4)

```

## Run it
```
python levels/L6_variational_hybrid/L6_05_qaoa_maxcut/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| exp(−iγ ZZ) | `qc.rzz(2γ, i, j)` | `qml.IsingZZ(2γ, wires=[i, j])` | `cirq.ZZPowGate(exponent=2γ/π, global_shift=−0.5)` |
| Built-in QAOA | `qiskit_algorithms` / `QAOAAnsatz` (not used) | `qml.qaoa` module (not used) | none |

## Buggy variant
`buggy/*_mixer_before_cost.py`: inside each layer, the mixer comes before the cost. \|+⟩^4 is unchanged by the first mixer, and the last cost layer is diagonal, so it changes no probability. **p = 2 collapses to p = 1.**

| Test | Catches the bug? |
|---|---|
| most likely bitstring is an optimal cut | **no** |
| ratio > 0.75 (beats random 0.625) | **no**: about 0.78 |
| p = 2 beats p = 1 | **yes**: never above 3.148 |
| p = 1 alone | **yes**: exactly 2.5, random guessing |
| ⟨C⟩ at fixed angles vs numpy reference | **yes** |
| optimiser settles | **yes**: it oscillates between 3.132 and 3.148 |

**Testing lesson:** "finds a good answer" is a weak oracle for QAOA. Check that more layers help, and compare ⟨C⟩ at fixed angles with an independent simulation.

## Exercise
Try the triangle graph: `run(common.START_P1, common.TRIANGLE)`. Max cut is 2 of 3 edges: what ratio does p = 1 reach? Why can a triangle never be cut completely?

## What I learned
- Alternate a cost Hamiltonian and a mixer Hamiltonian, then optimise the angles.
- Bug to watch for: inside each layer, the mixer comes before the cost. |+⟩^4 is unchanged by the first mixer, and the last cost layer is diagonal, so it changes no probability. p = 2 collapses to p = 1.
- Testing: "finds a good answer" is a weak oracle for QAOA. Check that more layers help, and compare ⟨C⟩ at fixed angles with an independent simulation.
