# L1-13 · Quantum random number generator

| | |
|---|---|
| Level | L1 Foundations · 1.4 Capstone |
| Concept | True randomness from superposition, and fair ranges |
| Qubits | 3 (any number) |
| Prerequisites | L1-03, L1-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
1. **Random bits:** H on every qubit, then measure. Each shot gives n independent 50/50 bits.
2. **Random numbers in a range:** for a dice (1–6) we need 3 bits, which give 0–7. Six values fit, two don't.
   We use **rejection sampling**: keep 0–5, throw away 6 and 7, draw again. Every face then has exactly 1/6.

On a simulator the randomness actually comes from a classical pseudo-random generator (that's why seeds work).
On real quantum hardware it comes from measurement itself: that's what makes a QRNG.

## Expected output
```
        ┌───┐ ░ ┌─┐      
   q_0: ┤ H ├─░─┤M├──────
        ├───┤ ░ └╥┘┌─┐   
   q_1: ┤ H ├─░──╫─┤M├───
        ├───┤ ░  ║ └╥┘┌─┐
   q_2: ┤ H ├─░──╫──╫─┤M├
        └───┘ ░  ║  ║ └╥┘
meas: 3/═════════╩══╩══╩═
                 0  1  2 
Random bits (8 shots of 3 qubits): ['101', '111', '110', '001', '010', '110', '000', '110']
Ten dice rolls: [6, 2, 3, 1, 4, 3, 3, 3, 4, 5]
No seed, changes every run: [3, 4, 3, 4, 6, 4, 1, 5, 5, 2]
```

## Run it
```
python levels/L1_foundations/L1_13_quantum_random_number_generator/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 1 circuit × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L1_13_hardware.py`.

| Check | Real device | Ideal |
|---|---|---|
| largest deviation of an outcome from 1/8 | 1.0 % | 0 |
| P(1) per qubit q0, q1, q2 | 0.503, 0.510, 0.495 | 0.5 each |
| dice faces 1-6 | 0.167, 0.154, 0.176, 0.169, 0.166, 0.168 | 0.167 each |

The bits come from real quantum measurements. Small deviations are shot noise plus a slight readout bias.

```
python levels/L1_foundations/L1_13_quantum_random_number_generator/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| H on many qubits | `qc.h(range(n))` | loop `qml.Hadamard(wires=w)` | `cirq.H.on_each(*qs)` |
| One result per shot | `.get_bitstrings()` | `qml.sample()` | `result.measurements["m"]` |

Qiskit writes bitstrings with qubit 0 on the **right**; PennyLane and Cirq put it on the **left**. For random numbers this doesn't matter (every bit is equally random), but it will matter a lot in L2.

## Buggy variant
`buggy/*_modulo_bias.py`: maps 0–7 onto 1–6 with `value % 6`. Since 6 → 0 and 7 → 1, the faces 1 and 2 come up **twice as often** (2/8 instead of 1/6).
Every single roll is a valid number from 1 to 6, so you'd never spot it by looking at outputs. Only a test of the **distribution** (6000 rolls) catches it.
This is a classic bug in classical code too: the quantum part is perfect, the post-processing ruins it.

## Exercise
How many bits do you need for a random number from 1 to 100? What fraction of draws will be rejected?

## What I learned
- True randomness from superposition, and fair ranges.
- Bug to watch for: maps 0–7 onto 1–6 with `value % 6`. Since 6 → 0 and 7 → 1, the faces 1 and 2 come up twice as often (2/8 instead of 1/6).
- On IBM hardware the bits were close to fair: each qubit gave P(1) within 0.01 of 0.5.
