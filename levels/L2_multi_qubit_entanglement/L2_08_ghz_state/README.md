# L2-08 · GHZ state

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | Many-qubit entanglement |
| Qubits | 3 (any n ≥ 2) |
| Prerequisites | L2-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**GHZ = (\|00…0⟩ + \|11…1⟩)/√2**: the Bell state (L2-06) stretched to n qubits.
```
q0 ── H ──●──────
          │
q1 ───────X──●───
             │
q2 ──────────X───
```
H on qubit 0, then a **chain of n−1 CNOTs**. Each qubit is a fair coin on its own, but all n always agree: you only see 000…0 or 111…1.

GHZ states are used in quantum networks (L12), in error-correction codes (L8), and in tests of quantum nonlocality (the GHZ game in L2).
They're also fragile: losing **one** qubit destroys the entanglement of all the rest, which makes GHZ a common benchmark for real hardware.

## Expected output
```
     ┌───┐          
q_0: ┤ H ├──■───────
     └───┘┌─┴─┐     
q_1: ─────┤ X ├──■──
          └───┘┌─┴─┐
q_2: ──────────┤ X ├
               └───┘
GHZ-3 counts: {'111': 497, '000': 503}   <- only all-0 or all-1
GHZ-5 counts: {'11111': 497, '00000': 503}   <- only all-0 or all-1
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_08_ghz_state/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 2 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L2_08_hardware.py`.

| State | P(all 0) | P(all 1) | P(all equal) | Distance from ideal |
|---|---|---|---|---|
| GHZ-3 | 0.490 | 0.471 | 0.961 | 0.039 |
| GHZ-5 | 0.474 | 0.461 | 0.935 | 0.065 |

GHZ-5 needs 4 CNOTs instead of 2, so it is noisier.

```
python levels/L2_multi_qubit_entanglement/L2_08_ghz_state/hardware.py
```

## Framework differences
All three use the same loop. Cirq's `format(k, f"0{n}b")` pads the bitstring to n digits (otherwise "000" would print as "0").

## Buggy variant
`buggy/*_off_by_one.py`: the loop runs `range(n - 2)` instead of `range(n - 1)`, a classic off-by-one. The last qubit is never linked and stays \|0⟩.
For n = 3 you get 000 and 110: still 50/50 and still "random-looking", so you have to check *which* outcomes appear.

## Exercise
Build GHZ a different way: H on qubit 0, then CNOTs **all from qubit 0** (0→1, 0→2, …). Is the state the same? Both versions have depth n. Can you get lower depth for n = 4? (Hint: once qubit 1 is set, it can be a control too, in parallel with qubit 0.)

## What I learned
- Many-qubit entanglement.
- Bug to watch for: the loop runs `range(n - 2)` instead of `range(n - 1)`, a classic off-by-one.
- On IBM hardware GHZ-5 (4 CNOTs) was noisier than GHZ-3 (2 CNOTs): 0.935 vs 0.961 all-equal.
