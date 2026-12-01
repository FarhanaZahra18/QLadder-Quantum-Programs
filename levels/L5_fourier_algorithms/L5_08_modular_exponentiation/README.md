# L5-08 · Modular exponentiation circuit

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.2 Phase estimation |
| Concept | Shor's "multiply by a mod 15" from real gates, no matrix |
| Qubits | 8 (4 counting + 4 work) |
| Prerequisites | L5-06, L3-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
L5-06 used a 16×16 permutation **matrix** for \|y⟩ → \|a·y mod 15⟩. Here the same operation is built from gates, using the fact that **15 = 2⁴ − 1**:

| Operation | Why | Gates (w0 = MSB) |
|---|---|---|
| × 2 mod 15 | doubling = rotate the 4 bits left by one | SWAP(w0,w1), SWAP(w1,w2), SWAP(w2,w3) |
| × 4, × 8 | rotate left 2 or 3 times | 6 or 9 SWAPs |
| × (−1) mod 15 | −y ≡ 15 − y = flip every bit | X on all 4 work qubits |
| × 7, × 11, × 13, × 14 | 7 = −8, 11 = −4, 13 = −2, 14 = −1 | rotate, then flip |

**Controlled** version: SWAP becomes controlled-SWAP and X becomes CNOT from the counting qubit. **Modular exponentiation** a^x mod 15: counting qubit j controls "× a^(2^(3−j)) mod 15", with the powers a^(2^k) mod 15 computed classically first. Shor then runs exactly as in L5-06 and gives identical results.

| Controlled multiplier | Gates |
|---|---|
| × 2 | 3 controlled-SWAPs |
| × 7 | 9 controlled-SWAPs + 4 CNOTs |

This shortcut only exists because 15 = 2⁴ − 1. A general N needs modular adders built from L3-08 or L5-03 style arithmetic, which is why real Shor circuits are so large.

## Expected output
```

     ┌───┐                                                                    »
q_0: ┤ H ├──────────────────────────────────────────────────────────────────X─»
     ├───┤                                                                  │ »
q_1: ┤ H ├───────────────────X──────────────────────────────────────────────┼─»
     ├───┤                   │                                              │ »
q_2: ┤ H ├─■──■──■──■──■──■──X──────────────────────────────────────────────┼─»
     ├───┤ │  │  │  │  │  │                                                 │ »
q_3: ┤ H ├─┼──┼──┼──┼──┼──┼──■──■──■──■──■──■──■──■──■───■────■────■────■───X─»
     └───┘ │  │  │  │  │  │  │  │  │  │  │  │  │  │  │ ┌─┴─┐  │    │    │     »
q_4: ──────X──┼──┼──X──┼──┼──X──┼──┼──X──┼──┼──X──┼──┼─┤ X ├──┼────┼────┼─────»
           │  │  │  │  │  │  │  │  │  │  │  │  │  │  │ └───┘┌─┴─┐  │    │     »
q_5: ──────X──X──┼──X──X──┼──X──X──┼──X──X──┼──X──X──┼──────┤ X ├──┼────┼─────»
              │  │     │  │     │  │     │  │     │  │      └───┘┌─┴─┐  │     »
q_6: ─────────X──X─────X──X─────X──X─────X──X─────X──X───────────┤ X ├──┼─────»
     ┌───┐       │        │        │        │        │           └───┘┌─┴─┐   »
q_7: ┤ X ├───────X────────X────────X────────X────────X────────────────┤ X ├───»
     └───┘                                                            └───┘   »
«                                                                      »
«q_0: ─────────────────────────────────────────■──────────────■────────»
«                                              │        ┌───┐ │        »
«q_1: ─────────────────────■─────────■─────────┼────────┤ H ├─┼────────»
«                    ┌───┐ │         │P(-π/2)  │        └───┘ │P(-π/4) »
«q_2: ──────■────────┤ H ├─┼─────────■─────────┼──────────────■────────»
«     ┌───┐ │P(-π/2) └───┘ │P(-π/4)            │P(-π/8)                »
«q_3: ┤ H ├─■──────────────■───────────────────■───────────────────────»
«     └───┘                                                            »
«q_4: ─────────────────────────────────────────────────────────────────»
«                                                                      »
«q_5: ─────────────────────────────────────────────────────────────────»
«                                                                      »
«q_6: ─────────────────────────────────────────────────────────────────»
«                                                                      »
«q_7: ─────────────────────────────────────────────────────────────────»
«                                                                      »
«               ┌───┐
«q_0: ─■────────┤ H ├
«      │P(-π/2) └───┘
«q_1: ─■─────────────
«                    
«q_2: ───────────────
«                    
«q_3: ───────────────
«                    
«q_4: ───────────────
«                    
«q_5: ───────────────
«                    
«q_6: ───────────────
«                    
«q_7: ───────────────
«                    
multiply by 7 (gates), y -> 7y mod 15: {1: 7, 2: 14, 4: 13, 7: 4, 8: 11, 11: 2, 13: 1, 14: 8}
control off leaves y unchanged: True
gates for controlled x7: {'cswap': 9, 'cx': 4}
a  | true r | peaks (P)                              | P(order right)
 2 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  | 0.75
 4 |   2    | {0: 0.5, 8: 0.5}                       | 0.5
 7 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  | 0.75
 8 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  | 0.75
11 |   2    | {0: 0.5, 8: 0.5}                       | 0.5
13 |   4    | {0: 0.25, 4: 0.25, 8: 0.25, 12: 0.25}  | 0.75
14 |   2    | {0: 0.5, 8: 0.5}                       | 0.5

```

## Run it
```
python levels/L5_fourier_algorithms/L5_08_modular_exponentiation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled-SWAP | `qc.cswap(c, a, b)` | `qml.CSWAP(wires=[c, a, b])` | `cirq.CSWAP(c, a, b)` |
| CNOT | `qc.cx(c, t)` | `qml.CNOT(wires=[c, t])` | `cirq.CNOT(c, t)` |

## Buggy variant
`buggy/*_negation_step_missing.py`: the "× (−1)" step (X on every work qubit) is dropped, so ×7 becomes ×8, ×11 becomes ×4, ×13 becomes ×2 and ×14 becomes ×1.

| Test | Catches the bug? |
|---|---|
| Shor end to end, a = 2, 4, 7, 8, 11, 13 | **no**: identical results, because a and −a have the **same order** mod 15 for these a |
| "does it factor 15?" for a = 14 | no: the correct code finds no factors for 14 either |
| order found for a = 14 | **yes**: P = 0 instead of 0.5 (−1 has order 2, but 1 has order 1) |
| multiplication table, e.g. 7 × 1 | **yes**: gives 8 |

**Testing lesson:** an algorithm that only needs a *property* of a component (here, the order) can't detect a component that is wrong but shares that property. Test the component directly, as in L4-01.

## Exercise
×8 uses 9 controlled-SWAPs (3 left rotations). Rewrite it as **one right rotation** (3 controlled-SWAPs). Do the tests still pass?

## What I learned
- Shor's "multiply by a mod 15" from real gates, no matrix.
- Bug to watch for: the "× (−1)" step (X on every work qubit) is dropped, so ×7 becomes ×8, ×11 becomes ×4, ×13 becomes ×2 and ×14 becomes ×1.
- Testing: an algorithm that only needs a *property* of a component (here, the order) can't detect a component that is wrong but shares that property. Test the component directly, as in L4-01.
