# L4-07 · Amplitude amplification

| | |
|---|---|
| Level | L4 Oracle algorithms · 4.2 Search |
| Concept | Grover for any starting state A\|0⟩ |
| Qubits | 3 |
| Prerequisites | L4-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Suppose some procedure A gives a **good** outcome with small probability a. Repeating A classically needs about 1/a tries. Amplitude amplification needs only about **1/√a** rounds.

| Step | Operation |
|---|---|
| Start | A\|000⟩, here A = RY(1.0) ⊗ RY(1.4) ⊗ RY(0.8) (not uniform) |
| Mark | flip the sign of every good state (as in Grover's oracle) |
| Reflect | about **A\|000⟩** = A · (reflect about \|000⟩) · A† |

After k rounds P(good) = sin²((2k + 1)θₐ) with θₐ = asin(√a). That is the same formula as L4-06, but a is no longer M/N.

| Case | a | Best k | P(good) at best k |
|---|---|---|---|
| skewed A, good = {111} | 0.0145 | 6 | 1.000 |
| skewed A, good = {110, 011} | 0.129 | 2 | 0.929 |
| uniform A (= Grover), good = {111} | 0.125 | 2 | 0.945 |

**Grover is the special case A = H⊗H⊗H.** For {111}: 6 rounds use A 13 times and give ~100%. Running A 13 times classically gives only about 17%.

## Expected output
```

      ┌───────┐  ░            ┌────────┐    ┌───┐                   ┌───┐»
q_0: ─┤ Ry(1) ├──░────────■───┤ Ry(-1) ├────┤ X ├────────────────■──┤ X ├»
     ┌┴───────┴┐ ░        │  ┌┴────────┴┐   ├───┤                │  ├───┤»
q_1: ┤ Ry(1.4) ├─░────────■──┤ Ry(-1.4) ├───┤ X ├────────────────■──┤ X ├»
     ├─────────┤ ░ ┌───┐┌─┴─┐└──┬───┬───┘┌──┴───┴───┐┌───┐┌───┐┌─┴─┐├───┤»
q_2: ┤ Ry(0.8) ├─░─┤ H ├┤ X ├───┤ H ├────┤ Ry(-0.8) ├┤ X ├┤ H ├┤ X ├┤ H ├»
     └─────────┘ ░ └───┘└───┘   └───┘    └──────────┘└───┘└───┘└───┘└───┘»
«      ┌───────┐            
«q_0: ─┤ Ry(1) ├────────────
«     ┌┴───────┴┐           
«q_1: ┤ Ry(1.4) ├───────────
«     └──┬───┬──┘┌─────────┐
«q_2: ───┤ X ├───┤ Ry(0.8) ├
«        └───┘   └─────────┘
skewed A             good=['111']: a = 0.0145, best k = 6, P(good) for k = 0..7: [0.014, 0.125, 0.321, 0.558, 0.782, 0.941, 1.0, 0.945]
skewed A             good=['110', '011']: a = 0.1294, best k = 2, P(good) for k = 0..3: [0.129, 0.797, 0.929, 0.287]
uniform A (= Grover) good=['111']: a = 0.1250, best k = 2, P(good) for k = 0..3: [0.125, 0.781, 0.945, 0.33]
uniform A (= Grover) good=['110', '011']: a = 0.2500, best k = 1, P(good) for k = 0..2: [0.25, 1.0, 0.25]

```

## Run it
```
python levels/L4_oracle_algorithms/L4_07_amplitude_amplification/qiskit_impl.py
```

## Framework differences
| A† | Code |
|---|---|
| Qiskit | `qc.ry(-t, i)` (or `circuit.inverse()`) |
| PennyLane | `qml.RY(-t, wires=i)` (or `qml.adjoint(prepare)(angles)`) |
| Cirq | `cirq.ry(-t)` (or `cirq.inverse(ops)`) |

Here the uniform A uses RY(π/2), not H. Both turn \|0⟩ into \|+⟩, and that's all the reflection depends on.

## Buggy variant
`buggy/*_reflection_about_uniform_state.py`: the reflection is copied from Grover. It uses **H layers instead of A and A†**, so it reflects about the uniform state, not about A\|000⟩.

| Test | Catches the bug? |
|---|---|
| uniform A (Grover case) | no: then A\|000⟩ *is* the uniform state, so it's exactly right |
| skewed A, good = {111} | **yes**: 0.779 instead of 1.0 |
| skewed A, good = {110, 011} | **yes**: 0.282 instead of 0.929 |

**Testing lesson:** when code generalises a known algorithm, testing it only on the old special case can't catch bugs in the new, general part.

## Exercise
Change A so that a for {111} is about 0.25. How many rounds are needed now? Check with `common.optimal_k`.

## What I learned
- Grover for any starting state A|0⟩.
- Bug to watch for: the reflection is copied from Grover. It uses H layers instead of A and A†, so it reflects about the uniform state, not about A|000⟩.
- Testing: when code generalises a known algorithm, testing it only on the old special case can't catch bugs in the new, general part.
