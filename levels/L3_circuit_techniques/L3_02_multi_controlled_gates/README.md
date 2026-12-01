# L3-02 · Multi-controlled gates

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | An X that fires only on one exact control pattern |
| Qubits | 3–5 (2–4 controls + 1 target) |
| Prerequisites | L2-05, L2-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A multi-controlled X (MCX) flips the target only when **every** control matches a pattern.

| Pattern | Fires when | Notes |
|---|---|---|
| all 1s (`111`) | q0 = q1 = q2 = 1 | Toffoli is the 2-control case (L2-05) |
| `101` | q0 = 1, q1 = 0, q2 = 1 | a `0` = "open" control: fires on 0 |

Patterns are written **qubit-0-first** throughout. Out of 2ⁿ inputs, exactly **one** fires.

**Why it matters:** Grover's oracle (L4) marks one item by firing on its bitstring; this is that gate.

**Cost:** hardware only has 1- and 2-qubit gates, so an MCX is broken into CNOTs. Without spare qubits the cost grows fast: 2 controls → 6, 3 → 14, 4 → 36, 5 → 80.

## Expected output
```

     ┌───┐ ░      
q_0: ┤ X ├─░───■──
     └───┘ ░   │  
q_1: ──────░───o──
     ┌───┐ ░   │  
q_2: ┤ X ├─░───■──
     └───┘ ░ ┌─┴─┐
q_3: ──────░─┤ X ├
           ░ └───┘
3 controls, all-ones pattern fires on: ['111']
3 controls, pattern 101 fires on:      ['101']
4 controls, pattern 0110 fires on:     ['0110']
CNOT cost on hardware: {'2 controls': 6, '3 controls': 14, '4 controls': 36, '5 controls': 80}

```

## Run it
```
python levels/L3_circuit_techniques/L3_02_multi_controlled_gates/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Gate | `XGate().control(n, ctrl_state=...)` | `qml.MultiControlledX(wires, control_values=[...])` | `cirq.X(t).controlled_by(*cs, control_values=[...])` |
| Pattern order | **string, read right-to-left** (rightmost = first control) | list, same order as wires | list, same order as controls |
| `101` → pass | `"101"` (palindrome) | `[1, 0, 1]` | `[1, 0, 1]` |
| `110` → pass | **`"011"`** | `[1, 1, 0]` | `[1, 1, 0]` |

Qiskit also has `qc.mcx(controls, target, ctrl_state=...)` with the same little-endian rule.

## Buggy variant
`buggy/*_wrong_control_order.py`: the pattern is applied in reversed qubit order (Qiskit: not reversing for `ctrl_state`; PennyLane/Cirq: reversing when they shouldn't). The gate fires on `011` instead of `110`.

**Testing lesson:** palindromic patterns (`111`, `101`, `0110`) give the same answer either way, so a test using only them **passes the buggy code**. Only an asymmetric pattern like `110` catches it. All-ones tests (the most common) can never catch it.

## Exercise
With 3 controls, how many of the 8 patterns would hide this bug? (Hint: count the palindromes.)

## What I learned
- An X that fires only on one exact control pattern.
- Bug to watch for: the pattern is applied in reversed qubit order (Qiskit: not reversing for `ctrl_state`; PennyLane/Cirq: reversing when they shouldn't).
- Testing: palindromic patterns (`111`, `101`, `0110`) give the same answer either way, so a test using only them passes the buggy code. Only an asymmetric pattern like `110` catches it. All-ones tests (the most common) can never catch it.
