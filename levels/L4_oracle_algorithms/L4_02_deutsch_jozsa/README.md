# L4-02 · Deutsch–Jozsa

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.1 Query algorithms |
| Concept | Constant vs balanced on n bits with one query |
| Qubits | 4 (3 inputs + 1 answer qubit) |
| Prerequisites | L4-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Deutsch (L4-01) on n bits. f: {0,1}³ → {0,1} is **promised** to be either constant (same value everywhere) or balanced (1 on exactly half the inputs).

| Approach | Queries needed (worst case, n = 3) |
|---|---|
| Classical, certain answer | 2ⁿ⁻¹ + 1 = **5** |
| Deutsch–Jozsa | **1** |

| Step | Operation |
|---|---|
| 1 | H on the 3 inputs, answer qubit → \|−⟩ |
| 2 | oracle: each \|x⟩ picks up the phase (−1)^f(x) (kickback, L3-01) |
| 3 | H on the inputs again, measure them |

**P(000) = 1 if constant, 0 if balanced.** For a constant f the phases are all equal, so the H layer sends everything back to \|000⟩. For a balanced f, half the phases cancel the other half exactly at 000.

**Test functions:** const0, const1, three parities f(x) = s·x (they return exactly s, which is L4-03's trick), and x0 ⊕ (x1·x2), a balanced function that is not a parity (so it spreads over 4 outcomes, none of them 000).

It isn't "trying all inputs at once and reading them out": a single measurement gives only one bitstring. The speed-up comes from interference answering one *global* yes/no question.

## Expected output
```

     ┌───┐      ░            ░ ┌───┐
q_0: ┤ H ├──────░───■────────░─┤ H ├
     ├───┤      ░   │        ░ ├───┤
q_1: ┤ H ├──────░───┼────■───░─┤ H ├
     ├───┤      ░   │    │   ░ ├───┤
q_2: ┤ H ├──────░───┼────■───░─┤ H ├
     ├───┤┌───┐ ░ ┌─┴─┐┌─┴─┐ ░ └───┘
q_3: ┤ X ├┤ H ├─░─┤ X ├┤ X ├─░──────
     └───┘└───┘ ░ └───┘└───┘ ░      
f            | true type | P(000) | says     | input distribution
const0       | constant  |   1.00 | constant | {'000': 1.0}
const1       | constant  |   1.00 | constant | {'000': 1.0}
parity_100   | balanced  |   0.00 | balanced | {'100': 1.0}
parity_011   | balanced  |   0.00 | balanced | {'011': 1.0}
parity_111   | balanced  |   0.00 | balanced | {'111': 1.0}
x0_xor_x1x2  | balanced  |   0.00 | balanced | {'100': 0.25, '101': 0.25, '110': 0.25, '111': 0.25}

```

## Run it
```
python levels/L4_oracle_algorithms/L4_02_deutsch_jozsa/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 6 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L4_02_hardware.py`.

| Function | P(000) | Answer | Truth |
|---|---|---|---|
| const0 | 0.981 | constant | constant |
| const1 | 0.978 | constant | constant |
| parity_100 | 0.018 | balanced | balanced |
| parity_011 | 0.007 | balanced | balanced |
| parity_111 | 0.003 | balanced | balanced |
| x0_xor_x1x2 | 0.062 | balanced | balanced |

All six correct with one query. x0 XOR (x1 AND x2) is the least clean, because its Toffoli becomes several two-qubit gates.

```
python levels/L4_oracle_algorithms/L4_02_deutsch_jozsa/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| H on a register | `qc.h(range(n))` | loop of `qml.Hadamard` | `cirq.H.on_each(*qubits)` |
| Probabilities of the inputs only | `probabilities([0, 1, 2])`, key reversed | `qml.probs(wires=[0, 1, 2])` | sum out the answer bit by hand |

## Buggy variant
`buggy/*_missing_final_h_layer.py`: the second H layer is forgotten. The inputs are measured before interference happens, so **P(000) = 1/8 for every f** and the classifier always says "balanced".

| Test set | Catches the bug? |
|---|---|
| balanced functions only | no: "balanced" is always the right answer for them |
| any constant function | **yes**: called balanced |

**Testing lesson:** a classifier that always gives the same answer passes every test drawn from that one class. Test every class, and especially the one that should give the opposite result.

## Exercise
Write a new balanced oracle that is not a parity and not the one above (hint: x1 ⊕ (x0·x2)). Check that P(000) = 0.

## What I learned
- Constant vs balanced on n bits with one query.
- Bug to watch for: the second H layer is forgotten. The inputs are measured before interference happens, so P(000) = 1/8 for every f and the classifier always says "balanced".
- Testing: a classifier that always gives the same answer passes every test drawn from that one class. Test every class, and especially the one that should give the opposite result.
- On IBM hardware all six functions were classified correctly with one query; the Toffoli-based one was least clean.
