# L3-10 · Arbitrary state preparation (by hand)

| | |
|---|---|
| Level | L3 Circuit techniques · 3.2 Arithmetic & data |
| Concept | Build any real-amplitude state from a tree of controlled-RY rotations |
| Qubits | 1–4 |
| Prerequisites | L3-09, L3-02, L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
L3-09 used a built-in (`StatePreparation`, `AmplitudeEmbedding`) to load amplitudes. Here we build that circuit ourselves.

**Idea: split the probability qubit by qubit** (a binary tree):

| Qubit | Rotations | Angle |
|---|---|---|
| q0 | 1 plain RY | θ = 2·atan2(‖right half‖, ‖left half‖) |
| q1 | 2 RYs, one per value of q0 (open/closed controls, L3-02) | same rule inside each half |
| q(n−1) | 2ⁿ⁻¹ RYs, controlled on all earlier qubits | θ = 2·atan2(a₁, a₀): **keeps the signs** |

That is 2ⁿ − 1 rotations in total. RY(θ)\|0⟩ = cos(θ/2)\|0⟩ + sin(θ/2)\|1⟩, so each split sends the right amount of probability left and right. Using `atan2` on the last level makes cos/sin take the signs of the two amplitudes, so negative amplitudes come out right.

**Limits:** real amplitudes only. Complex phases need a second tree of RZ rotations (see the exercise). The controls are expensive (L3-02): this is why amplitude encoding is costly.

## Expected output
```

     ┌────────────┐                              
q_0: ┤ Ry(2.0797) ├───────o──────────────■───────
     └────────────┘┌──────┴──────┐┌──────┴──────┐
q_1: ──────────────┤ Ry(-0.6435) ├┤ Ry(-2.3806) ├
                   └─────────────┘└─────────────┘
target              | rotations | fidelity | prepared amplitudes
[1,2,3,4]           |         3 | 1.000000 | [0.183 0.365 0.548 0.73 ]
Bell-like [1,0,0,1] |         3 | 1.000000 | [0.707 0.    0.    0.707]
signs [1,-1,-1,1]   |         3 | 1.000000 | [ 0.5 -0.5 -0.5  0.5]
signs [3,-1,2,-5]   |         3 | 1.000000 | [ 0.48  -0.16   0.32  -0.801]
3q [1..8]           |         7 | 1.000000 | [0.07 0.14 0.21 0.28 0.35 0.42 0.49 0.56]
3q signs            |         7 | 1.000000 | [ 0.182 -0.364  0.     0.728 -0.109  0.291  0.4   -0.218]

```
Qiskit draws open controls (value 0) as `o` and closed controls (value 1) as `■`.

## Run it
```
python levels/L3_circuit_techniques/L3_10_arbitrary_state_prep/qiskit_impl.py
```

## Framework differences
| Controlled RY on a prefix | Code |
|---|---|
| Qiskit | `RYGate(θ).control(k, ctrl_state=prefix[::-1], annotated=True)` |
| PennyLane | `qml.ctrl(qml.RY(θ, wires=k), control=[0..k-1], control_values=[...])` |
| Cirq | `cirq.ry(θ)(q[k]).controlled_by(*q[:k], control_values=[...])` |

- **Qiskit:** `ctrl_state` is little-endian, so the prefix is reversed. Qiskit 2.6 also warns unless `annotated=` is passed to `RYGate.control`.
- **Cirq:** simulated in complex128.

## Buggy variant
`buggy/*_signs_dropped.py`: the angle tree is built from \|v\| instead of v, so every amplitude comes out positive.

| Test | Catches the bug? |
|---|---|
| non-negative targets like `[1,2,3,4]` (most example data) | no |
| comparing only probabilities \|a\|² | no |
| any target with a negative amplitude, comparing amplitudes | **yes**: `[1,-1,-1,1]` gives fidelity 0 |

**Testing lesson:** probabilities can't see signs or phases. A state-prep test must compare amplitudes (or fidelity) and include negative values.

## Exercise
Which target would need complex phases: `[1, 1j]/√2` or `[1, -1]/√2`? Which one can this circuit prepare?

## What I learned
- Build any real-amplitude state from a tree of controlled-RY rotations.
- Bug to watch for: the angle tree is built from |v| instead of v, so every amplitude comes out positive.
- Testing: probabilities can't see signs or phases. A state-prep test must compare amplitudes (or fidelity) and include negative values.
