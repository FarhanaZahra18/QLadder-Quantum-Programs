# L2-06 · Bell state \|Φ+⟩

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | Entanglement: perfectly correlated randomness |
| Qubits | 2 |
| Prerequisites | L1-03, L2-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
```
q0 ── H ──●──
          │
q1 ───────X──
```
1. H puts qubit 0 into (\|0⟩ + \|1⟩)/√2.
2. CNOT copies "whatever qubit 0 is" onto qubit 1.

Result: **\|Φ+⟩ = (\|00⟩ + \|11⟩)/√2**

- Each qubit **on its own** is a fair coin: 50% 0, 50% 1.
- But together they **always agree**: you only ever see 00 or 11, never 01 or 10.
- The state **can't be written** as (state of q0) ⊗ (state of q1). That is what *entangled* means.

**Concurrence** measures this for two qubits: for a\|00⟩ + b\|01⟩ + c\|10⟩ + d\|11⟩ it is 2\|ad − bc\|.
0 means not entangled (a product state); 1 means maximally entangled. \|Φ+⟩ has concurrence 1.

## Expected output
```
     ┌───┐     
q_0: ┤ H ├──■──
     └───┘┌─┴─┐
q_1: ─────┤ X ├
          └───┘
Statevector (|00>,|01>,|10>,|11>): [0.707+0.j 0.   +0.j 0.   +0.j 0.707+0.j]
Counts: {'11': 497, '00': 503}   <- only 00 and 11: the qubits always agree
Concurrence: 1.0   (1 = maximally entangled)
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_06_bell_state/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 1 circuit × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L2_06_hardware.py`.

| P(00) | P(11) | P(01) + P(10) | <ZZ> | Distance from ideal |
|---|---|---|---|---|
| 0.500 | 0.480 | 0.020 | 0.961 | 0.020 |

About 2 % of shots disagree (01 or 10): gate and readout errors. Ideal: 0.5, 0.5, 0, 1, 0.

```
python levels/L2_multi_qubit_entanglement/L2_06_bell_state/hardware.py
```

## Framework differences
Same two gates everywhere: Qiskit `qc.h(0); qc.cx(0, 1)`, PennyLane `qml.Hadamard(0); qml.CNOT([0, 1])`, Cirq `cirq.H(q0), cirq.CNOT(q0, q1)`.
For \|Φ+⟩ bit order doesn't change the counts (00 and 11 read the same both ways), but it does for the other Bell states (L2-07).

## Buggy variant
`buggy/*_h_on_target.py`: H on qubit 1 instead of qubit 0. The control stays \|0⟩, so the CNOT never fires.
You get \|0⟩\|+⟩: counts 00 and 01, **concurrence 0**: no entanglement at all.
It still produces a random-looking 50/50, so you have to check **which** outcomes appear, not just that the results are random.

## Exercise
Add an X on qubit 1 before measuring. Which outcomes do you see now? Is the state still entangled?

## What I learned
- Entanglement: perfectly correlated randomness.
- Bug to watch for: H on qubit 1 instead of qubit 0. The control stays |0⟩, so the CNOT never fires.
- On IBM hardware about 2 % of shots disagreed (01 or 10), from gate and readout errors.
