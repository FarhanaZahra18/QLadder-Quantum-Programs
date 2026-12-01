# L4-04 · Simon's algorithm

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.1 Query algorithms |
| Concept | Find a hidden XOR period: quantum sampling + classical algebra |
| Qubits | 6 (3 inputs + 3 outputs) |
| Prerequisites | L4-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**Promise:** f(x) = f(x ⊕ s) for a hidden s ≠ 000 (each output appears exactly twice), *or* s = 000 (f is one-to-one). Find s.

| Approach | Queries (n bits) |
|---|---|
| Classical | about 2^(n/2): you must find a collision f(x) = f(x′) |
| Simon | about n quantum runs + classical algebra |

**Quantum part** (one run):

| Step | Operation |
|---|---|
| 1 | H on the inputs |
| 2 | oracle: \|x⟩\|0⟩ → \|x⟩\|f(x)⟩ |
| 3 | H on the inputs, measure them → a random **y with y·s = 0 (mod 2)** |

**Classical part:** collect a few y's, then find the non-zero s that is orthogonal to all of them (mod 2). With n − 1 independent y's it is unique. If no non-zero s fits, f is one-to-one (s = 000).

The oracle copies x into the outputs, then XORs x_j (j = the first 1 in s) into every output where sᵢ = 1.

**Why it matters:** this is the first exponential speed-up, and the direct ancestor of Shor's algorithm (L5): Shor finds a period of a *modular* function instead of an XOR one.

## Expected output
```

     ┌───┐ ░                           ░ ┌───┐┌─┐      
q_0: ┤ H ├─░───■──────────────■────■───░─┤ H ├┤M├──────
     ├───┤ ░   │              │    │   ░ ├───┤└╥┘┌─┐   
q_1: ┤ H ├─░───┼────■─────────┼────┼───░─┤ H ├─╫─┤M├───
     ├───┤ ░   │    │         │    │   ░ ├───┤ ║ └╥┘┌─┐
q_2: ┤ H ├─░───┼────┼────■────┼────┼───░─┤ H ├─╫──╫─┤M├
     └───┘ ░ ┌─┴─┐  │    │  ┌─┴─┐  │   ░ └───┘ ║  ║ └╥┘
q_3: ──────░─┤ X ├──┼────┼──┤ X ├──┼───░───────╫──╫──╫─
           ░ └───┘┌─┴─┐  │  └───┘┌─┴─┐ ░       ║  ║  ║ 
q_4: ──────░──────┤ X ├──┼───────┤ X ├─░───────╫──╫──╫─
           ░      └───┘┌─┴─┐     └───┘ ░       ║  ║  ║ 
q_5: ──────░───────────┤ X ├───────────░───────╫──╫──╫─
           ░           └───┘           ░       ║  ║  ║ 
c: 3/══════════════════════════════════════════╩══╩══╩═
                                               0  1  2 
f for s = 110: {'000': '000', '001': '001', '010': '010', '011': '011', '100': '010', '101': '011', '110': '000', '111': '001'}
secret | measured y's (20 shots) | recovered
110    | ['000', '001', '110', '111'] | 110
101    | ['000', '010', '101', '111'] | 101
011    | ['000', '011', '100', '111'] | 011
111    | ['000', '011', '101', '110'] | 111
100    | ['000', '001', '010', '011'] | 100
000    | ['000', '001', '010', '011', '100', '101', '110', '111'] | 000

```
For s = 110, the y's are exactly the strings with y·110 = 0 (mod 2): 000, 001, 110, 111.

## Run it
```
python levels/L4_oracle_algorithms/L4_04_simon/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Measure only the inputs | `qc.measure(range(n), range(n))` | `qml.sample(wires=[0..n-1])` | `cirq.measure(*q[:n], key="y")` |
| Bit order of results | reverse the keys | q0 first | q0 first |

The classical solver is plain Python, the same in all three.

## Buggy variant
`buggy/*_dot_product_not_mod2.py`: the solver computes y·s **without mod 2**, so 1 + 1 = 2 counts as non-zero and the true s gets rejected. The quantum part is correct.

| Secret | Catches the bug? |
|---|---|
| one 1 (100, 010, 001), or 000 | no: y·s is never 2 |
| two or more 1s (110, 101, 011, 111) | **yes**: wrongly answers 000 ("one-to-one") |
| solver unit test: `find_secret(["001", "110"])` | **yes** |

**Testing lesson:** in a hybrid algorithm the classical part can be wrong even when the quantum part is perfect. Test it on its own, with inputs where 1 + 1 actually happens.

## Exercise
With s = 101, which four y's can appear? Check them against the output for s = 101.

## What I learned
- Find a hidden XOR period: quantum sampling + classical algebra.
- Bug to watch for: the solver computes y·s without mod 2, so 1 + 1 = 2 counts as non-zero and the true s gets rejected.
- Testing: in a hybrid algorithm the classical part can be wrong even when the quantum part is perfect. Test it on its own, with inputs where 1 + 1 actually happens.
