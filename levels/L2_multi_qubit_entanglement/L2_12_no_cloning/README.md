# L2-12 · No-cloning demo

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | You can't copy an unknown quantum state |
| Qubits | 2 |
| Prerequisites | L2-02, L2-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Try to copy qubit 0 onto a blank qubit 1 using a CNOT:

| Input | After CNOT | Two real copies would be | Fidelity | Copied? |
|---|---|---|---|---|
| \|0⟩\|0⟩ | \|00⟩ | \|00⟩ | 1.00 | yes |
| \|1⟩\|0⟩ | \|11⟩ | \|11⟩ | 1.00 | yes |
| \|+⟩\|0⟩ | (\|00⟩ + \|11⟩)/√2 | \|+⟩\|+⟩ | **0.50** | **no**: you get a Bell state |

**Fidelity** = \|⟨a\|b⟩\|² measures how close two states are (1 = identical).

**The no-cloning theorem:** no circuit, however clever, can copy an *unknown* quantum state. A copier that works for \|0⟩ and \|1⟩ is forced, by linearity, to entangle a superposition instead of copying it.

Why it matters: it's what makes quantum key distribution secure (BB84, L2-16) — an eavesdropper can't copy the qubits to read them later. It's also why quantum error correction (L8) can't simply keep backup copies.

## Expected output
```
     ┌───┐ ░      
q_0: ┤ H ├─░───■──
     └───┘ ░ ┌─┴─┐
q_1: ──────░─┤ X ├
           ░ └───┘
copy |0>:  fidelity with |0>|0> = 1.00  ->  copied
copy |1>:  fidelity with |1>|1> = 1.00  ->  copied
copy |+>:  fidelity with |+>|+> = 0.50  ->  FAILED
copy |->:  fidelity with |->|-> = 0.00  ->  FAILED
copy |+i>:  fidelity with |+i>|+i> = 0.25  ->  FAILED
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_12_no_cloning/qiskit_impl.py
```

## Framework differences
Same CNOT everywhere. `common.py` holds the NumPy fidelity helper used by all three.

## Buggy variant
`buggy/*_weak_copy_check.py`: the *check* is wrong, not the circuit. It only compares each qubit's Z-basis probabilities. For \|+⟩ everything is 50/50 anyway, so it reports **"copied!"**, a claim the no-cloning theorem says is impossible.
Like L1-11, this is a weak test oracle: it passes things that aren't true. Comparing full states (fidelity) catches it.

## Exercise
Is a state you **know** (say, you prepared \|+⟩ yourself) clonable? Why doesn't that contradict the theorem?

## What I learned
- You can't copy an unknown quantum state.
- Bug to watch for: the *check* is wrong, not the circuit. It only compares each qubit's Z-basis probabilities.
