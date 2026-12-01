# L3-08 · Quantum half / full adder

| | |
|---|---|
| Level | L3 Circuit techniques · 3.2 Arithmetic & data |
| Concept | Reversible addition with Toffoli (AND) and CNOT (XOR) |
| Qubits | 3 (half), 4 (full), 6 (2-bit adder) |
| Prerequisites | L2-05, L2-02, L3-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Quantum gates must be reversible, so an adder can't just overwrite its inputs. **Toffoli = AND** into a fresh qubit and **CNOT = XOR**.

| Circuit | Qubits (qubit-0-first) | Result |
|---|---|---|
| Half adder | a, b, carry | b ← a ⊕ b (sum), carry = a·b |
| Full adder | a, b, cin, cout | cin ← a ⊕ b ⊕ cin (sum), cout = majority(a, b, cin); a, b restored |
| 2-bit adder | a0, a1, b0, b1, c1, c2 | half adder on bit 0, full adder on bit 1 → sum bits (b0, c1, c2) |

**Full adder gate order:**

| # | Gate | Effect |
|---|---|---|
| 1 | Toffoli(a, b → cout) | cout = a·b |
| 2 | CNOT(a → b) | b = a ⊕ b |
| 3 | Toffoli(b, cin → cout) | cout ^= (a ⊕ b)·cin → majority |
| 4 | CNOT(b → cin) | cin = sum |
| 5 | CNOT(a → b) | restore b |

Step 3 must come **before** step 4: it needs the original cin.

**Why it matters:** on superposition inputs the same circuit adds many numbers at once. Arithmetic like this builds the oracles in Grover (L4) and the modular arithmetic in Shor (L5).

## Expected output
```

     ┌───┐ ░                                    
q_0: ┤ X ├─░───■─────────■──────────────────────
     ├───┤ ░   │         │                      
q_1: ┤ X ├─░───┼────■────┼────■──────────────■──
     ├───┤ ░   │    │  ┌─┴─┐  │              │  
q_2: ┤ X ├─░───■────┼──┤ X ├──┼──────────────┼──
     └───┘ ░   │    │  └───┘┌─┴─┐          ┌─┴─┐
q_3: ──────░───┼────■───────┤ X ├──■────■──┤ X ├
           ░ ┌─┴─┐  │       └───┘  │  ┌─┴─┐└───┘
q_4: ──────░─┤ X ├──┼──────────────■──┤ X ├─────
           ░ └───┘┌─┴─┐          ┌─┴─┐└───┘     
q_5: ──────░──────┤ X ├──────────┤ X ├──────────
           ░      └───┘          └───┘          
Half adder  a b -> sum carry: {'00': (0, 0), '01': (1, 0), '10': (1, 0), '11': (0, 1)}
Full adder  a b cin -> sum cout:
    {'000': (0, 0), '001': (1, 0), '010': (1, 0), '011': (0, 1)}
    {'100': (1, 0), '101': (0, 1), '110': (0, 1), '111': (1, 1)}
2-bit adder x + y:
    0+0=0  0+1=1  0+2=2  0+3=3
    1+0=1  1+1=2  1+2=3  1+3=4
    2+0=2  2+1=3  2+2=4  2+3=5
    3+0=3  3+1=4  3+2=5  3+3=6

```

## Run it
```
python levels/L3_circuit_techniques/L3_08_quantum_adder/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Toffoli | `qc.ccx(a, b, t)` | `qml.Toffoli(wires=[a, b, t])` | `cirq.TOFFOLI(a, b, t)` |
| Read the result | `probabilities_dict()`, key reversed | `argmax(qml.probs(...))` | `argmax(abs(final_state_vector))` |

Only basis inputs are used here, so each output is a single bitstring.

## Buggy variant
`buggy/*_carry_gate_order_swapped.py`: steps 3 and 4 of the full adder are swapped, so the carry is computed from the **sum** instead of cin. It is wrong exactly when a ≠ b on that bit.

| Test set | Catches the bug? |
|---|---|
| 0+0, 0+1, 1+0, 1+1 (top bits both 0) | no |
| doubling: 2+2, 3+3 (top bits equal) | no |
| any x + y whose top bits differ (8 of 16), e.g. 1+3 | **yes**: 1 + 3 gives 0 |

**Testing lesson:** a gate-order bug can hide behind "obvious" small cases. Test the whole truth table when it is this small.

## Exercise
Remove step 5 from the full adder. Are the sum and carry still right? What is left in b, and why does L3-03 care?

## What I learned
- Reversible addition with Toffoli (AND) and CNOT (XOR).
- Bug to watch for: steps 3 and 4 of the full adder are swapped, so the carry is computed from the sum instead of cin.
- Testing: a gate-order bug can hide behind "obvious" small cases. Test the whole truth table when it is this small.
