# L5-06 · Shor's algorithm: factor 15

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.2 Phase estimation |
| Concept | Factoring = order finding (phase estimation) + classical number theory |
| Qubits | 8 (4 counting + 4 work) |
| Prerequisites | L5-04, L4-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
To factor N = 15, pick a with gcd(a, 15) = 1 and find its **order** r: the smallest r with aʳ ≡ 1 (mod 15). If r is even and a^(r/2) ≢ −1, then gcd(a^(r/2) ± 1, 15) are factors.

**Quantum part: order finding = phase estimation (L5-04)**

| Step | Operation |
|---|---|
| 1 | work register = 1 (\|0001⟩), H on 4 counting qubits |
| 2 | counting qubit j controls U^(2^(3−j)), where **U\|y⟩ = \|a·y mod 15⟩** |
| 3 | inverse QFT → m; the eigenphases of U are s/r, so m/16 ≈ s/r for a random s |

**Classical part**

| Step | Operation |
|---|---|
| 4 | continued fractions: m/16 → s/r (`Fraction.limit_denominator`); the denominator is a guess for r |
| 5 | **check aʳ ≡ 1**; if not, try 2r, 3r, … (needed when s and r share a factor, e.g. 8/16 = 1/2 but r = 4) |
| 6 | factors = gcd(a^(r/2) ± 1, 15) |

| a | order r | measured m | P(order right) | factors |
|---|---|---|---|---|
| 2, 7, 8, 13 | 4 | 0, 4, 8, 12 | 0.75 (m = 0 gives nothing) | 3, 5 |
| 4, 11 | 2 | 0, 8 | 0.50 | 3, 5 |
| 14 | 2 | 0, 8 | 0.50 | none: 14 ≡ −1, an "unlucky" a; pick another |

Like Simon (L4-04), Shor is **hybrid**: the quantum part samples, the classical part solves. U is given as a 16×16 permutation matrix (a small hard-coded case); L5-08 builds it from gates.

## Expected output
```

     ┌───┐                                                                     »
q_0: ┤ H ├────■────────────────────────────────X───────────────────────────────»
     ├───┤    │                                │                               »
q_1: ┤ H ├────┼────────■─────────────────X─────┼──────────────────────■────────»
     ├───┤    │        │                 │     │                ┌───┐ │        »
q_2: ┤ H ├────┼────────┼────────■────────X─────┼───────■────────┤ H ├─┼────────»
     ├───┤    │        │        │              │ ┌───┐ │P(-π/2) └───┘ │P(-π/4) »
q_3: ┤ H ├────┼────────┼────────┼────────■─────X─┤ H ├─■──────────────■────────»
     └───┘┌───┴───┐┌───┴───┐┌───┴───┐┌───┴───┐   └───┘                         »
q_4: ─────┤3      ├┤3      ├┤3      ├┤3      ├─────────────────────────────────»
          │       ││       ││       ││       │                                 »
q_5: ─────┤2      ├┤2      ├┤2      ├┤2      ├─────────────────────────────────»
          │  x7^8 ││  x7^4 ││  x7^2 ││  x7^1 │                                 »
q_6: ─────┤1      ├┤1      ├┤1      ├┤1      ├─────────────────────────────────»
     ┌───┐│       ││       ││       ││       │                                 »
q_7: ┤ X ├┤0      ├┤0      ├┤0      ├┤0      ├─────────────────────────────────»
     └───┘└───────┘└───────┘└───────┘└───────┘                                 »
«                                                  ┌───┐
«q_0: ───────────■──────────────■─────────■────────┤ H ├
«                │        ┌───┐ │         │P(-π/2) └───┘
«q_1: ─■─────────┼────────┤ H ├─┼─────────■─────────────
«      │P(-π/2)  │        └───┘ │P(-π/4)                
«q_2: ─■─────────┼──────────────■───────────────────────
«                │P(-π/8)                               
«q_3: ───────────■──────────────────────────────────────
«                                                       
«q_4: ──────────────────────────────────────────────────
«                                                       
«q_5: ──────────────────────────────────────────────────
«                                                       
«q_6: ──────────────────────────────────────────────────
«                                                       
«q_7: ──────────────────────────────────────────────────
«                                                       
a  | true r | measured m (P)                         | P(order right) | P(factors found) | factors
 2 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  |     0.75       |      0.75        | (3, 5)
 4 |   2    | {0: 0.5, 8: 0.5}                       |     0.50       |      0.50        | (3, 5)
 7 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  |     0.75       |      0.75        | (3, 5)
 8 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  |     0.75       |      0.75        | (3, 5)
11 |   2    | {0: 0.5, 8: 0.5}                       |     0.50       |      0.50        | (3, 5)
13 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  |     0.75       |      0.75        | (3, 5)
14 |   2    | {0: 0.5, 8: 0.5}                       |     0.50       |      0.00        | None

```

## Run it
```
python levels/L5_fourier_algorithms/L5_06_shor_factor_15/qiskit_impl.py
```

## Framework differences
| Controlled U^(2^k) (16×16 matrix) | Code |
|---|---|
| Qiskit | `UnitaryGate(U).control(1)` on `[c] + work[::-1]` (matrix little-endian, L3-06) |
| PennyLane | `qml.ControlledQubitUnitary(U, wires=[c] + work)` |
| Cirq | `cirq.MatrixGate(U).controlled().on(c, *work)` |

The classical post-processing is the same plain Python (`fractions.Fraction`) in all three.

## Buggy variant
`buggy/*_order_not_verified.py`: step 5 is skipped. The fraction's denominator is taken as r with no check that aʳ ≡ 1. For a = 7, measuring m = 8 gives 8/16 = 1/2, so r = 2 instead of 4.

| Test | Catches the bug? |
|---|---|
| "Does it factor 15?" (P(factors found)) | **no**: still 0.75. With the wrong r = 2, gcd(7 − 1, 15) = 3 by luck |
| bases with order 2 (a = 4, 11) | no |
| "Is the order right?" for a = 7 (P = 0.5 instead of 0.75) | **yes** |
| `order_from_m(7, 8)` unit test | **yes**: returns 2 |

**Testing lesson:** the final answer can be right for the wrong reason. Check the intermediate result (the order), not only the output (the factors).

## Exercise
Factor 21 instead (harder): which a has an order that works, and how many counting qubits do you need? (Hint: a = 2 has order 6 mod 21; 6 does not divide 16, so the peaks are no longer exact.)

## What I learned
- Factoring = order finding (phase estimation) + classical number theory.
- Bug to watch for: step 5 is skipped. The fraction's denominator is taken as r with no check that aʳ ≡ 1.
- Testing: the final answer can be right for the wrong reason. Check the intermediate result (the order), not only the output (the factors).
