# L5-05 · Quantum counting

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.2 Phase estimation |
| Concept | Count marked items: phase estimation on the Grover operator |
| Qubits | 8 (5 counting + 3 search) |
| Prerequisites | L5-04, L4-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Grover (L4-06) *finds* a marked item, but needs to know how many there are (M) to choose the number of iterations. Quantum counting *estimates M* without finding any of them.

| Step | Operation |
|---|---|
| 1 | search register → \|s⟩ (uniform), H on the 5 counting qubits |
| 2 | counting qubit j controls G^(2^(4−j)), with G = Grover iteration (L4-05) |
| 3 | inverse QFT on the counting register → outcome m |
| 4 | φ = m/32,  **M = 8·sin²(π·φ)**, rounded |

On \|s⟩, G is a rotation by 2θ with sin²θ = M/N, so its eigenphases are φ = θ/π and 1 − θ/π. Both give the same M, which is why there are two equally likely peaks (m and 32 − m).

| M | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Counted (t = 5) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |

G is given as an 8×8 matrix built from the oracle and diffusion of L4. G^(2^k) is computed as a matrix power, one controlled gate per counting qubit.

## Expected output
```

     ┌───┐                                                                »
q_0: ┤ H ├────■─────────────────────────────────────X─────────────────────»
     ├───┤    │                                     │                     »
q_1: ┤ H ├────┼───────■───────────────────────X─────┼─────────────────────»
     ├───┤    │       │                       │     │                     »
q_2: ┤ H ├────┼───────┼───────■───────────────┼─────┼─────────────────────»
     ├───┤    │       │       │               │     │                ┌───┐»
q_3: ┤ H ├────┼───────┼───────┼───────■───────X─────┼───────■────────┤ H ├»
     ├───┤    │       │       │       │             │ ┌───┐ │P(-π/2) └───┘»
q_4: ┤ H ├────┼───────┼───────┼───────┼───────■─────X─┤ H ├─■─────────────»
     ├───┤┌───┴───┐┌──┴───┐┌──┴───┐┌──┴───┐┌──┴───┐   └───┘               »
q_5: ┤ H ├┤2      ├┤2     ├┤2     ├┤2     ├┤2     ├───────────────────────»
     ├───┤│       ││      ││      ││      ││      │                       »
q_6: ┤ H ├┤1 G^16 ├┤1 G^8 ├┤1 G^4 ├┤1 G^2 ├┤1 G^1 ├───────────────────────»
     ├───┤│       ││      ││      ││      ││      │                       »
q_7: ┤ H ├┤0      ├┤0     ├┤0     ├┤0     ├┤0     ├───────────────────────»
     └───┘└───────┘└──────┘└──────┘└──────┘└──────┘                       »
«                                                                       »
«q_0: ──────────────────────────────────────────────■───────────────────»
«                                                   │                   »
«q_1: ─────────────────────■──────────────■─────────┼──────────■────────»
«                          │        ┌───┐ │         │          │P(-π/2) »
«q_2: ─■─────────■─────────┼────────┤ H ├─┼─────────┼──────────■────────»
«      │         │P(-π/2)  │        └───┘ │P(-π/4)  │                   »
«q_3: ─┼─────────■─────────┼──────────────■─────────┼───────────────────»
«      │P(-π/4)            │P(-π/8)                 │P(-π/16)           »
«q_4: ─■───────────────────■────────────────────────■───────────────────»
«                                                                       »
«q_5: ──────────────────────────────────────────────────────────────────»
«                                                                       »
«q_6: ──────────────────────────────────────────────────────────────────»
«                                                                       »
«q_7: ──────────────────────────────────────────────────────────────────»
«                                                                       »
«                                        ┌───┐
«q_0: ─■──────────────■─────────■────────┤ H ├
«      │        ┌───┐ │         │P(-π/2) └───┘
«q_1: ─┼────────┤ H ├─┼─────────■─────────────
«      │        └───┘ │P(-π/4)                
«q_2: ─┼──────────────■───────────────────────
«      │P(-π/8)                               
«q_3: ─■──────────────────────────────────────
«                                             
«q_4: ────────────────────────────────────────
«                                             
«q_5: ────────────────────────────────────────
«                                             
«q_6: ────────────────────────────────────────
«                                             
«q_7: ────────────────────────────────────────
«                                             
true M | most likely m | P(m)  | M = 8 sin^2(pi m / 32) | counted
  0    |       0       | 1.00  |         0.00           |   0
  1    |      28       | 0.35  |         1.17           |   1
  2    |      27       | 0.34  |         1.78           |   2
  3    |       7       | 0.38  |         3.22           |   3
  4    |      24       | 0.50  |         4.00           |   4
  5    |       9       | 0.38  |         4.78           |   5
  6    |      11       | 0.34  |         6.22           |   6
  7    |      12       | 0.35  |         6.83           |   7
  8    |      16       | 1.00  |         8.00           |   8

```
For a pair of equally likely peaks, the "most likely m" printed can differ between frameworks (e.g. 4 or 28): `argmax` picks either twin depending on rounding. The counted M is the same.

## Run it
```
python levels/L5_fourier_algorithms/L5_05_quantum_counting/qiskit_impl.py
```

## Framework differences
| Controlled G^k (8×8 matrix) | Code |
|---|---|
| Qiskit | `UnitaryGate(Gk).control(1)` on `[c] + search[::-1]`: matrix is little-endian, so the search qubits are reversed (L3-06) |
| PennyLane | `qml.ControlledQubitUnitary(Gk, wires=[c] + search)` |
| Cirq | `cirq.MatrixGate(Gk).controlled().on(c, *search)` |

## Buggy variant
`buggy/*_counting_register_too_small.py`: only **3** counting qubits instead of 5. The phase is then too coarse to tell neighbouring values of M apart.

| M | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Counted (t = 3) | 0 | 1 | **1** | **4** | 4 | **4** | **7** | 7 | 8 |

**Testing lesson:** the usual examples (none marked, one marked, half marked, all marked) all pass. Precision bugs only show up for "in-between" values, so test the whole range.

## Exercise
With t = 4 counting qubits, which values of M are counted wrongly? (Hint: compute 8·sin²(π·m/16) for the nearest m.)

## What I learned
- Count marked items: phase estimation on the Grover operator.
- Bug to watch for: only 3 counting qubits instead of 5. The phase is then too coarse to tell neighbouring values of M apart.
- Testing: the usual examples (none marked, one marked, half marked, all marked) all pass. Precision bugs only show up for "in-between" values, so test the whole range.
