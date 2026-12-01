# L2-17 · E91 (Ekert) protocol

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Key distribution from Bell pairs, secured by a Bell test |
| Qubits | 2 per round |
| Prerequisites | L2-06, L2-16 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**E91** (Ekert, 1991). A source sends Alice and Bob one half each of a Bell pair \|Φ+⟩, round after round (4000 rounds here).
Each picks a random measurement **angle** in the X–Z plane of the Bloch sphere (0 = Z, π/2 = X):

| | angle 1 | angle 2 | angle 3 |
|---|---|---|---|
| Alice | 0 | π/4 | π/2 |
| Bob | π/4 | π/2 | 3π/4 |

Measuring "along angle t" = RY(−t), then a normal Z measurement.

For \|Φ+⟩ the correlation is **E(a, b) = cos(a − b)** (+1 = always same bit, −1 = always opposite). After all rounds, they announce their angles (not results):
- **Same angle** (π/4–π/4 or π/2–π/2): perfectly correlated bits → the **secret key** (~2/9 of rounds).
- **(a1 or a3) with (b1 or b3)**: compute the CHSH value
  **S = E(a1,b1) − E(a1,b3) + E(a3,b1) + E(a3,b3)**.

| | S | Key error rate |
|---|---|---|
| Honest Bell pairs | ≈ 2√2 ≈ **2.83** | 0% |
| Eve measured Bob's qubit | ≈ **1.41** (≤ 2) | ~35–40% |
| Any classical (non-entangled) source | can never exceed **2** | |

**Why it works:** S > 2 is impossible without entanglement (the CHSH inequality, L2-18). If Eve measures a qubit in transit, she breaks the entanglement and S falls below 2, so the Bell test itself detects her.

S is *estimated* from ~440 rounds per angle pair, so it wobbles by about ±0.1. A value like 2.94 is sampling noise, not "more than quantum".

## Expected output
```
       ┌───┐      ┌───────┐  ┌─┐   
  q_0: ┤ H ├──■───┤ Ry(0) ├──┤M├───
       └───┘┌─┴─┐┌┴───────┴─┐└╥┘┌─┐
  q_1: ─────┤ X ├┤ Ry(-π/4) ├─╫─┤M├
            └───┘└──────────┘ ║ └╥┘
eve: 1/═══════════════════════╬══╬═
                              ║  ║ 
res: 2/═══════════════════════╩══╩═
                              0  1 
Eve OFF: S = 2.94 (classical limit 2, quantum max 2.83)   key 926 bits, QBER = 0.0%
Eve ON : S = 1.41 (classical limit 2, quantum max 2.83)   key 926 bits, QBER = 37.8%
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_17_e91_ekert_protocol/qiskit_impl.py
```

## How the code is organised
`common.py` holds the protocol (random angles, key extraction, CHSH value), shared by all three. Each `*_impl.py` only builds and runs the 2-qubit measurement circuit.

## Framework differences
Eve's interception is a mid-circuit measurement. ⚠️ Qiskit's `StatevectorSampler` **refuses any mid-circuit measurement** ("cannot handle mid-circuit measurements", qiskit 2.6.2), not just `if_test`; we use Aer's `SamplerV2`.

## Buggy variant
`buggy/*_wrong_angles.py`: Bob is given Alice's angle list. The key rounds now pair *different* angles (~15% errors) and S drops to exactly 2: no violation. With **no eavesdropper**, the protocol wrongly concludes the channel is insecure.

## Exercise
What value of S do you get if Alice and Bob share \|Ψ−⟩ instead of \|Φ+⟩? (Hint: E(a, b) changes sign.)

## What I learned
- Key distribution from Bell pairs, secured by a Bell test.
- Bug to watch for: Bob is given Alice's angle list. The key rounds now pair *different* angles (~15% errors) and S drops to exactly 2: no violation.
