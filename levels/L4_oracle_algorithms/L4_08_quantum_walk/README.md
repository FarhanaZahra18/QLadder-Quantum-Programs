# L4-08 · Discrete-time quantum walk

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.3 Quantum walks |
| Concept | Coin + shift on a cycle: spreads like t, not √t |
| Qubits | 5 (1 coin + 4 position = 16 sites) |
| Prerequisites | L2-02, L3-02, L3-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A walker sits on a ring of 16 sites (start: site 8). Each step:

| Step | Gate | Effect |
|---|---|---|
| Coin | H on the coin qubit | "toss" the coin (in superposition) |
| Shift | controlled +1 / −1 on the position register | coin 1 → right, coin 0 → left (mod 16) |

The start coin is (\|0⟩ + i\|1⟩)/√2, so the walk is left–right symmetric. **+1** flips each position bit when the coin and all lower bits are 1 (multi-controlled X, L3-02; reversible arithmetic, L3-08). **−1** is the same gates in reverse order with the coin negated.

| Steps t | Spread, quantum | Spread, classical (= √t) | P(back at start) q vs c |
|---|---|---|---|
| 3 | 1.732 | 1.732 | 0 vs 0 |
| 4 | 2.236 | 2.000 | 0.125 vs 0.375 |
| 7 | **3.841** | 2.646 | 0 vs 0 |

The paths **interfere**, so the walker spreads about linearly in t (ballistic) instead of like √t. Up to t = 3 the two walks happen to give the same distribution; they separate from t = 4 on. Quantum walks are the basis of several search and graph algorithms.

Every circuit is checked against a direct NumPy simulation of the coined walk (`common.quantum_probs`).

## Expected output
```

     ┌───┐┌───┐ ░ ┌───┐                    ┌───┐                    ┌───┐
q_0: ┤ H ├┤ S ├─░─┤ H ├──■────■────■────■──┤ X ├──■────■────■────■──┤ X ├
     ├───┤└───┘ ░ └───┘┌─┴─┐  │    │    │  └───┘  │    │    │  ┌─┴─┐└───┘
q_1: ┤ X ├──────░──────┤ X ├──┼────┼────┼─────────┼────┼────┼──┤ X ├─────
     └───┘      ░      └─┬─┘┌─┴─┐  │    │         │    │  ┌─┴─┐└─┬─┘     
q_2: ───────────░────────■──┤ X ├──┼────┼─────────┼────┼──┤ X ├──■───────
                ░        │  └─┬─┘┌─┴─┐  │         │  ┌─┴─┐└─┬─┘  │       
q_3: ───────────░────────■────■──┤ X ├──┼─────────┼──┤ X ├──■────■───────
                ░        │    │  └─┬─┘┌─┴─┐     ┌─┴─┐└─┬─┘  │    │       
q_4: ───────────░────────■────■────■──┤ X ├─────┤ X ├──■────■────■───────
                ░                     └───┘     └───┘                    
t | spread quantum | spread classical | P(back at start) quantum vs classical
0 |     0.000      |      0.000       | 1.000 vs 1.000
1 |     1.000      |      1.000       | 0.000 vs 0.000
2 |     1.414      |      1.414       | 0.500 vs 0.500
3 |     1.732      |      1.732       | 0.000 vs 0.000
4 |     2.236      |      2.000       | 0.125 vs 0.375
5 |     2.828      |      2.236       | 0.000 vs 0.000
6 |     3.354      |      2.449       | 0.125 vs 0.312
7 |     3.841      |      2.646       | 0.000 vs 0.000
t = 7, P(site 0..15): [0.    0.008 0.    0.211 0.    0.18  0.    0.102 0.    0.102 0.    0.18
 0.    0.211 0.    0.008]

```

## Run it
```
python levels/L4_oracle_algorithms/L4_08_quantum_walk/qiskit_impl.py
```

## Framework differences
| Multi-controlled X | Code |
|---|---|
| Qiskit | `qc.mcx(controls, target)` |
| PennyLane | `qml.MultiControlledX(wires=controls + [target])` |
| Cirq | `cirq.X(target).controlled_by(*controls)` |

| Probabilities of the position register only | |
|---|---|
| Qiskit | `probabilities([4, 3, 2, 1])`: list the LSB first so index = site |
| PennyLane | `qml.probs(wires=[1, 2, 3, 4])` |
| Cirq | reshape to (coin, site) and sum out the coin |

## Buggy variant
`buggy/*_coin_only_first_step.py`: the coin is tossed only on the **first** step. After that, each half of the walker keeps going in one direction: two spikes at ±t.

| Test | Catches the bug? |
|---|---|
| distribution after 1 step | no: identical |
| "quantum spreads faster than classical" | no: the bug spreads even *faster* (spread = t) |
| full distribution after 2+ steps (vs NumPy reference) | **yes**: e.g. P(start) at t = 2 is 0 instead of 0.5 |

**Testing lesson:** a property test ("spreads faster") can be passed by the wrong program, sometimes *better* than by the right one. Compare the whole output against an independent reference.

## Exercise
Start the coin in \|0⟩ instead (remove the S gate and the first H). Predict which way the walker drifts, then check `position_probs(7)`.

## What I learned
- Coin + shift on a cycle: spreads like t, not √t.
- Bug to watch for: the coin is tossed only on the first step. After that, each half of the walker keeps going in one direction: two spikes at ±t.
- Testing: a property test ("spreads faster") can be passed by the wrong program, sometimes *better* than by the right one. Compare the whole output against an independent reference.
