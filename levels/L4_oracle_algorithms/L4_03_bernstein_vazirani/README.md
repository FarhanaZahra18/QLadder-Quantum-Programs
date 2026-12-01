# L4-03 · Bernstein–Vazirani

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.1 Query algorithms |
| Concept | Find a hidden bitstring with one query |
| Qubits | n + 1 (up to 6 here) |
| Prerequisites | L4-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
An oracle hides a secret string s and computes **f(x) = s·x mod 2** (a parity function, as in L4-02).

| Approach | Queries to learn s (n bits) |
|---|---|
| Classical | **n**: ask x = 100…, 010…, … to get one bit each |
| Bernstein–Vazirani | **1** |

The circuit is exactly Deutsch–Jozsa's: H on the inputs, answer qubit in \|−⟩, oracle, H, measure. The oracle is one CNOT from each input i where sᵢ = 1. After the final H layer the inputs are in the state \|s⟩, so **every shot returns s**.

## Expected output
```

     ┌───┐      ░                 ░ ┌───┐┌─┐         
q_0: ┤ H ├──────░───■─────────────░─┤ H ├┤M├─────────
     ├───┤      ░   │             ░ ├───┤└╥┘┌─┐      
q_1: ┤ H ├──────░───┼────■────────░─┤ H ├─╫─┤M├──────
     ├───┤      ░   │    │        ░ ├───┤ ║ └╥┘┌─┐   
q_2: ┤ H ├──────░───┼────┼────────░─┤ H ├─╫──╫─┤M├───
     ├───┤      ░   │    │        ░ ├───┤ ║  ║ └╥┘┌─┐
q_3: ┤ H ├──────░───┼────┼────■───░─┤ H ├─╫──╫──╫─┤M├
     ├───┤┌───┐ ░ ┌─┴─┐┌─┴─┐┌─┴─┐ ░ └───┘ ║  ║  ║ └╥┘
q_4: ┤ X ├┤ H ├─░─┤ X ├┤ X ├┤ X ├─░───────╫──╫──╫──╫─
     └───┘└───┘ ░ └───┘└───┘└───┘ ░       ║  ║  ║  ║ 
c: 4/═════════════════════════════════════╩══╩══╩══╩═
                                          0  1  2  3 
secret | counts (100 shots) | recovered | queries: classical vs quantum
1      | {'1': 100}         | 1         | 1 vs 1
10     | {'10': 100}        | 10        | 2 vs 1
110    | {'110': 100}       | 110       | 3 vs 1
1101   | {'1101': 100}      | 1101      | 4 vs 1
10011  | {'10011': 100}     | 10011     | 5 vs 1

```

## Run it
```
python levels/L4_oracle_algorithms/L4_03_bernstein_vazirani/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 5 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L4_03_hardware.py`.

| Secret | Most frequent result | P(secret) |
|---|---|---|
| 1 | 1 | 0.981 |
| 10 | 10 | 0.977 |
| 110 | 110 | 0.903 |
| 1101 | 1101 | 0.885 |
| 10011 | 10011 | 0.872 |

Every secret recovered in one query. Longer secrets use more CNOTs, so P(secret) drops.

```
python levels/L4_oracle_algorithms/L4_03_bernstein_vazirani/hardware.py
```

## Framework differences
| Reading the result | Order of the bits | What to do |
|---|---|---|
| Qiskit `get_counts()` | **little-endian**: last qubit first | reverse each key |
| PennyLane `qml.sample(wires=[0..n-1])` | wire order (q0 first) | nothing |
| Cirq `measure(*qubits, key="s")` | the order the qubits are listed (q0 first) | nothing |

## Buggy variant
`buggy/*_secret_reversed.py`: the bits are read in the wrong order (Qiskit: keys not reversed; PennyLane/Cirq: reversed when they shouldn't be). The secret comes out backwards.

| Secret | Catches the bug? |
|---|---|
| palindromes: `1`, `101`, `0110`, `11011`, `111` | no |
| `1101` → returns `1011` | **yes** |
| `00001` → returns `10000` | **yes** |

**Testing lesson:** bit order is an easy mistake in Qiskit, and it has come up throughout this dataset (L3-02, L3-06). Always include at least one asymmetric test input (here, one with a single 1 at the end).

## Exercise
Find the 5-bit secret `01101` with one query. How many queries would a classical program need?

## What I learned
- Find a hidden bitstring with one query.
- Bug to watch for: the bits are read in the wrong order (Qiskit: keys not reversed; PennyLane/Cirq: reversed when they shouldn't be).
- Testing: bit order is an easy mistake in Qiskit, and it has come up throughout this dataset (L3-02, L3-06). Always include at least one asymmetric test input (here, one with a single 1 at the end).
- On IBM hardware every secret was recovered in one query; longer secrets need more CNOTs, so P(secret) drops.
