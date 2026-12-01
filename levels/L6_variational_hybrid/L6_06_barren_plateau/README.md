# L6-06 · Barren plateau demo

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.2 Optimisation |
| Concept | Gradients of random circuits vanish as the number of qubits grows |
| Qubits | 2 to 6 |
| Prerequisites | L6-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Random hardware-efficient circuits (McClean et al., 2018): RY(π/4) on every qubit, then 6 layers of [RY·RZ on every qubit, CZ chain].

For each n = 2…6, draw **80 random circuits** (seeded) and compute the parameter-shift gradient (L6-02) of the cost with respect to the **first** RY angle. Then look at its variance.

| Cost | Var(∂E/∂θ) from n = 2 to 6 | Why |
|---|---|---|
| global ⟨Z⊗Z⊗…⊗Z⟩ | 0.114 → 0.005, roughly halves per qubit | **barren plateau** |
| local ⟨Z0 Z1⟩ | about 0.07 to 0.11, roughly flat | local costs are less affected at this depth |

Mean of every gradient is about 0, so a small variance means a typical gradient is tiny. The optimiser sees an almost flat landscape and needs exponentially many shots to find a direction.

## Expected output
```

     ┌─────────┐┌────────────┐┌────────────┐   ┌────────────┐┌────────────┐                  ┌────────────┐┌────────────┐                 ┌────────────┐┌────────────┐                 ┌───────────┐┌─────────────┐                  ┌────────────┐┌────────────┐                    
q_0: ┤ Ry(π/4) ├┤ Ry(5.2212) ├┤ Rz(2.2679) ├─■─┤ Ry(4.7898) ├┤ Rz(4.5007) ├────────────────■─┤ Ry(4.0644) ├┤ Rz(4.6248) ├───────────────■─┤ Ry(6.1028) ├┤ Rz(1.8769) ├───────────────■─┤ Ry(4.199) ├┤ Rz(0.19365) ├────────────────■─┤ Ry(5.8207) ├┤ Rz(4.7299) ├───────────────■────
     ├─────────┤├────────────┤├────────────┤ │ └────────────┘├────────────┤ ┌────────────┐ │ └────────────┘├────────────┤┌────────────┐ │ └────────────┘├────────────┤┌────────────┐ │ └───────────┘├─────────────┤ ┌────────────┐ │ └────────────┘├────────────┤┌────────────┐ │    
q_1: ┤ Ry(π/4) ├┤ Ry(4.4154) ├┤ Rz(5.4043) ├─■───────■───────┤ Ry(2.9353) ├─┤ Rz(3.5969) ├─■───────■───────┤ Ry(2.5055) ├┤ Rz(3.1867) ├─■───────■───────┤ Ry(2.9081) ├┤ Rz(5.6022) ├─■───────■──────┤ Ry(0.96633) ├─┤ Rz(5.4747) ├─■───────■───────┤ Ry(6.1414) ├┤ Rz(4.7735) ├─■──■─
     ├─────────┤├────────────┤├────────────┤         │       ├────────────┤┌┴────────────┤         │       ├────────────┤├────────────┤         │       ├────────────┤├────────────┤         │      ├─────────────┤┌┴────────────┤         │       ├────────────┤├───────────┬┘    │ 
q_2: ┤ Ry(π/4) ├┤ Ry(4.0295) ├┤ Rz(3.4455) ├─────────■───────┤ Ry(4.6893) ├┤ Rz(0.39938) ├─────────■───────┤ Ry(1.4371) ├┤ Rz(4.0853) ├─────────■───────┤ Ry(3.4646) ├┤ Rz(2.6481) ├─────────■──────┤ Ry(0.99425) ├┤ Rz(0.18515) ├─────────■───────┤ Ry(5.7982) ├┤ Rz(2.164) ├─────■─
     └─────────┘└────────────┘└────────────┘                 └────────────┘└─────────────┘                 └────────────┘└────────────┘                 └────────────┘└────────────┘                └─────────────┘└─────────────┘                 └────────────┘└───────────┘       
80 random circuits per n, 6 layers, gradient w.r.t. the first RY angle
n | Var(dE/dt) global <Z..Z> | Var(dE/dt) local <Z0 Z1> | mean |grad| global
2 | 0.11448                      | 0.11448                   | 0.2823
3 | 0.06516  (x0.57)             | 0.08801                   | 0.2049
4 | 0.03834  (x0.59)             | 0.07438                   | 0.1612
5 | 0.01415  (x0.37)             | 0.07245                   | 0.0937
6 | 0.00501  (x0.35)             | 0.07290                   | 0.0521

```

## Run it
```
python levels/L6_variational_hybrid/L6_06_barren_plateau/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Probabilities q0-first | `Statevector(qc).reverse_qargs().probabilities()` | `qml.probs(wires=range(n))` | `abs(final_state_vector)**2` |
| One circuit per n | rebuilt each call | one QNode per n, cached | rebuilt each call |
| Gradient | parameter shift by hand (all three, so the numbers match) | `qml.grad` would also work | by hand |

## Buggy variant
`buggy/*_rng_reseeded_each_sample.py`: the random generator is re-created with the same seed for every sample, so all 80 "random" circuits are the **same circuit**. Every gradient sample is identical and the variance is exactly 0.

| Test | Catches the bug? |
|---|---|
| Var(global) at n = 6 is tiny (< 0.01) | **no**: it is 0 |
| variance never grows with n | **no**: 0 ≤ 0 |
| Var at n = 2 is about 0.114 | **yes**: 0 |
| local cost still has a gradient | **yes**: 0 |
| samples are different circuits | **yes** |

**Testing lesson:** the bug produces exactly the result the demo expects. When a result confirms your hypothesis, check the inputs (are the samples really random?) and a control case (local cost, small n).

## Exercise
Change `LAYERS` from 6 to 2. Predict first: does the global-cost variance still fall as fast with n? Then run it.

## What I learned
- Gradients of random circuits vanish as the number of qubits grows.
- Bug to watch for: the random generator is re-created with the same seed for every sample, so all 80 "random" circuits are the same circuit.
- Testing: the bug produces exactly the result the demo expects. When a result confirms your hypothesis, check the inputs (are the samples really random?) and a control case (local cost, small n).
