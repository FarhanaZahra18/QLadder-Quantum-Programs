# L8-01 · Bit-flip code (3 qubits)

| | |
|---|---|
| Level | L8 Error correction · 8.1 Basic codes |
| Concept | Protect one qubit against a bit flip by spreading it over three, and find the flip without measuring the data |
| Qubits | 5 (3 data, 2 syndrome) |
| Prerequisites | L2-02, L3-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Step | Gates | Effect |
|---|---|---|
| Encode | CNOT q0→q1, CNOT q0→q2 | a\|0⟩ + b\|1⟩ → a\|000⟩ + b\|111⟩ (not three copies: no cloning) |
| Error | X on at most one data qubit | |
| Syndrome | q3 = q0 ⊕ q1, q4 = q1 ⊕ q2 | compares neighbours; says nothing about a and b |
| Correct | syndrome → qubit to fix | 00 nothing · 10 q0 · 11 q1 · 01 q2 |
| Decode | CNOT q0→q2, CNOT q0→q1 | the original state is back on q0 |

Here the correction is done with controlled X gates (the "if" happens inside the circuit). On hardware it uses a real mid-circuit measurement and a classical "if" (see below).

With independent flips of probability p on each data qubit the code fails only for 2 or 3 flips:

| p | 0.01 | 0.1 | 0.3 |
|---|---|---|---|
| unprotected | 0.01 | 0.1 | 0.3 |
| with the code: 3p² − 2p³ | 0.0003 | 0.028 | 0.216 |

The failure rate is checked for the logical state \|0⟩, where a logical X turns the result fully into \|1⟩.

## Expected output
```

     ┌─────────┐           ░       ░                     ┌───┐                    ┌──────────┐
q_0: ┤ Ry(1.2) ├──■────■───░───────░───■─────────────────┤ X ├────────────■────■──┤ Ry(-1.2) ├
     └─────────┘┌─┴─┐  │   ░ ┌───┐ ░   │                 └─┬─┘┌───┐       │  ┌─┴─┐└──────────┘
q_1: ───────────┤ X ├──┼───░─┤ X ├─░───┼────■────■─────────┼──┤ X ├───────┼──┤ X ├────────────
                └───┘┌─┴─┐ ░ └───┘ ░   │    │    │         │  └─┬─┘┌───┐┌─┴─┐└───┘            
q_2: ────────────────┤ X ├─░───────░───┼────┼────┼────■────┼────┼──┤ X ├┤ X ├─────────────────
                     └───┘ ░       ░ ┌─┴─┐┌─┴─┐  │    │    │    │  └─┬─┘└───┘                 
q_3: ──────────────────────░───────░─┤ X ├┤ X ├──┼────┼────■────■────o────────────────────────
                           ░       ░ └───┘└───┘┌─┴─┐┌─┴─┐  │    │    │                        
q_4: ──────────────────────░───────░───────────┤ X ├┤ X ├──o────■────■────────────────────────
                           ░       ░           └───┘└───┘                                     
error on | syndrome (q3 q4) | P(original state recovered), theta = 0, pi, 1.2
  None   | 00               | 1.000, 1.000, 1.000
  0      | 10               | 1.000, 1.000, 1.000
  1      | 11               | 1.000, 1.000, 1.000
  2      | 01               | 1.000, 1.000, 1.000
two flips (q0, q1), logical |0>: 0.0  <- the code fails: it 'corrects' q2 instead
bit-flip probability p = 0.01: logical error 0.00030 (3p^2 - 2p^3 = 0.00030), unprotected 0.01
bit-flip probability p = 0.05: logical error 0.00725 (3p^2 - 2p^3 = 0.00725), unprotected 0.05
bit-flip probability p = 0.1: logical error 0.02800 (3p^2 - 2p^3 = 0.02800), unprotected 0.1
bit-flip probability p = 0.3: logical error 0.21600 (3p^2 - 2p^3 = 0.21600), unprotected 0.3

```

## Run it
```
python levels/L8_error_correction/L8_01_bit_flip_code/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc078p5s2omc7388s2c0`, physical qubits [105, 106, 117, 107, 104], 17 circuits × 1024 shots, with a real mid-circuit syndrome measurement and a classical if. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L8_01_hardware.py`.

| Error | Measured syndrome | Recovered, θ = 0 | θ = π | θ = 1.2 | Recovered without correction (θ = 0) |
|---|---|---|---|---|---|
| none | 00 | 0.961 | 0.891 | 0.819 | 0.981 |
| q0 | 10 | 0.849 | 0.864 | 0.871 | 0.033 |
| q1 | 11 | 0.899 | 0.859 | 0.882 | 0.970 |
| q2 | 01 | 0.954 | 0.911 | 0.863 | 0.972 |

Two flips (q0 and q1) with correction: recovered 0.112: the code fails, as expected.

Every syndrome is right and every single flip is fixed (an uncorrected flip on q0 is recovered only 3% of the time). The values are below 1 because the 5-qubit circuit needs about 20 CZs after routing on IBM's heavy-hex layout, and because the data qubits wait idle while the classical decision is made: even with no error, the correcting circuit recovers 0.96 against 0.98 without it, and superpositions (θ = 1.2) lose the most during that wait.

```
python levels/L8_error_correction/L8_01_bit_flip_code/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| "if syndrome = s, fix qubit t" | `XGate().control(2, ctrl_state=s[::-1])` (little-endian string) | `qml.MultiControlledX(control_values=[...])` | `X.controlled_by(q3, q4, control_values=[...])` |
| Mid-circuit measurement + classical if | `qc.if_test((register, value))` (hardware part) | `qml.measure` + `qml.cond` (not used) | `cirq.measure` + `.with_classical_controls` (not used) |

## Buggy variant
`buggy/*_wrong_syndrome_table.py`: the table sends syndrome 10 to q2 and 01 to q0.

| Test | Catches the bug? |
|---|---|
| no error: state recovered | **no** |
| error on q1: state recovered | **no**: 11 still points to q1 |
| syndrome identifies the error | **no**: the syndrome is right, the action is wrong |
| error on q0 or q2: state recovered | **yes**: the wrong qubit is flipped, giving two errors |

**Testing lesson:** test every entry of a lookup table, not just the middle one or the "no error" case.

## Exercise
Flip q0 and q2 together. Predict first: the syndrome, which qubit gets "corrected", and whether the logical state survives.

## What I learned
- Protect one qubit against a bit flip by spreading it over three, and find the flip without measuring the data.
- Bug to watch for: the table sends syndrome 10 to q2 and 01 to q0.
- Testing: test every entry of a lookup table, not just the middle one or the "no error" case.
- On IBM hardware every syndrome was right and every single flip was fixed; values stayed below 1 because of routing and idle time.
