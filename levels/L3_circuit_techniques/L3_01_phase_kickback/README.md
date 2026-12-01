# L3-01 · Phase kickback

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | A controlled gate can change the control, not the target |
| Qubits | 2 |
| Prerequisites | L2-03, L1-09 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Normally a controlled gate changes the **target**. But if the target is an **eigenstate** of the gate, the target stays the same and the eigenvalue (a phase) gets **kicked back onto the control**.

**Part 1: CNOT, control in \|+⟩.** What happens to the control depends on the target:

| Target | Is it an eigenstate of X? | Control afterwards |
|---|---|---|
| \|−⟩ | yes, eigenvalue **−1** | flips to **\|−⟩** (100%); target unchanged |
| \|+⟩ | yes, eigenvalue +1 | stays \|+⟩ |
| \|0⟩ or \|1⟩ | no | gets **entangled** with the target (50/50, see L2-06) |

So \|+⟩\|−⟩ → \|−⟩\|−⟩: the "controlled-NOT" actually changed the *control*.

**Part 2: controlled-P(φ), target \|1⟩** (eigenvalue e^(iφ)): the control goes from \|+⟩ to (\|0⟩ + e^(iφ)\|1⟩)/√2. An H then turns that phase into a measurable probability, **P(1) = sin²(φ/2)**, the same interference curve as L1-09.

**Why it matters:** this is how quantum algorithms "read" a function. Deutsch–Jozsa, Bernstein–Vazirani and Grover (L4) put their answer qubit in \|−⟩ so the oracle's answer appears as a phase on the input qubits. Phase estimation (L5) uses Part 2 with many controls.

## Expected output
```
     ┌───┐      ░      
q_0: ┤ H ├──────░───■──
     ├───┤┌───┐ ░ ┌─┴─┐
q_1: ┤ X ├┤ H ├─░─┤ X ├
     └───┘└───┘ ░ └───┘
target |0>:  control flipped to |-> with probability 0.50
target |1>:  control flipped to |-> with probability 0.50
target |+>:  control flipped to |-> with probability 0.00
target |->:  control flipped to |-> with probability 1.00
state after CNOT with target |->: [ 0.5+0.j -0.5+0.j -0.5+0.j  0.5+0.j]  = |->|->
controlled-P(0.00) on |1>: control reads 1 after H with P = 0.00
controlled-P(1.57) on |1>: control reads 1 after H with P = 0.50
controlled-P(3.14) on |1>: control reads 1 after H with P = 1.00
```

## Run it
```
python levels/L3_circuit_techniques/L3_01_phase_kickback/qiskit_impl.py
```

## Framework differences
| Controlled-P(φ) | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| | `qc.cp(phi, c, t)` | `qml.ControlledPhaseShift(phi, wires=[c, t])` | `cirq.CZPowGate(exponent=phi/pi)(c, t)` |

Qiskit's `Statevector.probabilities([0])` gives qubit 0's own probabilities, whatever the bit order.

## Buggy variant
`buggy/*_target_not_minus.py`: the target meant to be \|−⟩ is made with H only (X forgotten), giving \|+⟩. That is *also* an eigenstate of X, but with eigenvalue +1, so **no phase is kicked back**. Nothing crashes; the kickback just silently doesn't happen. In L4 this exact slip makes an oracle algorithm return the wrong answer.

## Exercise
Replace the CNOT with a CZ and use target \|1⟩. Does the control flip? Why does CZ not need the target in \|−⟩?

## What I learned
- A controlled gate can change the control, not the target.
- Bug to watch for: the target meant to be |−⟩ is made with H only (X forgotten), giving |+⟩.
