# L5-07 · Discrete logarithm (tiny case)

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.2 Phase estimation |
| Concept | Shor's second algorithm: find x in h = gˣ mod p |
| Qubits | 7 (2 + 2 exponent qubits, 3 work qubits) |
| Prerequisites | L5-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Given g, p and h = gˣ mod p, find x. This problem protects Diffie–Hellman and elliptic-curve cryptography, and Shor's algorithm solves it too. Tiny case: **p = 5, g = 2**, whose powers 1, 2, 4, 3, 1 repeat every **r = 4** steps.

| Step | Operation |
|---|---|
| 1 | H on two exponent registers a and b (2 qubits each); work = 1 |
| 2 | work = gᵃ·hᵇ mod 5 (controlled multiplications by g^(2^k) and h^(2^k)) |
| 3 | inverse QFT on a and on b → measure (c, d) |
| 4 | if c is invertible mod r: **x = d·c⁻¹ (mod r)**; check gˣ = h |

Since gᵃhᵇ = g^(a + x·b), only pairs with **d ≡ x·c (mod 4)** can be measured. That is a hidden period, just as in Simon (L4-04) and order finding (L5-06).

| x | h | Outcomes (c, d), 1/4 each | P(x found) |
|---|---|---|---|
| 0 | 1 | (0,0) (1,0) (2,0) (3,0) | 0.5 (c = 1 or 3) |
| 3 | 3 | (0,0) (1,3) (2,2) (3,1) | 0.5 |

Multiplication mod 5 is given as an 8×8 permutation matrix (small hard-coded case, like L5-06).

## Expected output
```

     ┌───┐                                      ┌───┐               
q_0: ┤ H ├───■─────────────X───────────■────────┤ H ├───────────────
     ├───┤   │             │    ┌───┐  │P(-π/2) └───┘               
q_1: ┤ H ├───┼──────■──────X────┤ H ├──■────────────────────────────
     ├───┤   │      │           └───┘                          ┌───┐
q_2: ┤ H ├───┼──────┼──────■──────────────X───────────■────────┤ H ├
     ├───┤   │      │      │              │     ┌───┐ │P(-π/2) └───┘
q_3: ┤ H ├───┼──────┼──────┼──────■───────X─────┤ H ├─■─────────────
     └───┘┌──┴──┐┌──┴──┐┌──┴──┐┌──┴──┐          └───┘               
q_4: ─────┤2    ├┤2    ├┤2    ├┤2    ├──────────────────────────────
          │     ││     ││     ││     │                              
q_5: ─────┤1 x4 ├┤1 x2 ├┤1 x4 ├┤1 x3 ├──────────────────────────────
     ┌───┐│     ││     ││     ││     │                              
q_6: ┤ X ├┤0    ├┤0    ├┤0    ├┤0    ├──────────────────────────────
     └───┘└─────┘└─────┘└─────┘└─────┘                              
x | h = 2^x mod 5 | outcomes (c, d): P                       | P(x found)
0 |       1       | {(0, 0): 0.25, (1, 0): 0.25, (2, 0): 0.25, (3, 0): 0.25} | 0.5
1 |       2       | {(0, 0): 0.25, (1, 1): 0.25, (2, 2): 0.25, (3, 3): 0.25} | 0.5
2 |       4       | {(0, 0): 0.25, (1, 2): 0.25, (2, 0): 0.25, (3, 2): 0.25} | 0.5
3 |       3       | {(0, 0): 0.25, (1, 3): 0.25, (2, 2): 0.25, (3, 1): 0.25} | 0.5

```

## Run it
```
python levels/L5_fourier_algorithms/L5_07_discrete_logarithm/qiskit_impl.py
```

## Framework differences
Same as L5-06: controlled matrix gates (Qiskit needs the work qubits reversed), built-in inverse QFT in PennyLane and Cirq, hand-built in Qiskit. The classical step is plain Python (`pow(c, -1, r)`).

## Buggy variant
`buggy/*_wrong_group_order.py`: the classical step works **mod p = 5** instead of mod the order **r = 4**. Exponents live mod r, not mod p. The quantum part is correct.

| x | Correct P(x found) | Buggy P(x found) | Catches the bug? |
|---|---|---|---|
| 0 | 0.5 | **0.75** | no: even "better" |
| 1 | 0.5 | **0.75** | no |
| 2 | 0.5 | 0.25 | **yes** |
| 3 | 0.5 | 0.25 | **yes** |

**Testing lesson:** x = 0 and 1 are the natural first test values, and here the wrong arithmetic happens to fit them, even more often than the right arithmetic. A success *threshold* ("at least 50%") can't tell; compare against the exact expected probability.

## Exercise
Use p = 13 and g = 2 (order 12). Why can't 2-qubit or 3-qubit exponent registers give exact peaks any more?

## What I learned
- Shor's second algorithm: find x in h = gˣ mod p.
- Bug to watch for: the classical step works mod p = 5 instead of mod the order r = 4.
- Testing: x = 0 and 1 are the natural first test values, and here the wrong arithmetic happens to fit them, even more often than the right arithmetic. A success *threshold* ("at least 50%") can't tell; compare against the exact expected probability.
