# L1-12 · Measuring in the X and Y bases

| | |
|---|---|
| Level | L1 Foundations · 1.3 Phase & bases |
| Concept | Basis change before measurement |
| Qubits | 1 |
| Prerequisites | L1-10, L1-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Quantum hardware only measures in the **Z basis** (\|0⟩ / \|1⟩). To measure along another axis of the Bloch sphere, rotate that axis onto Z first:

| Basis | Gates before measuring | Outcome "0" means | Outcome "1" means |
|---|---|---|---|
| Z | none | \|0⟩ | \|1⟩ |
| X | H | \|+⟩ | \|−⟩ |
| Y | S†, then H | \|+i⟩ | \|−i⟩ |

Result: each of the six cardinal states is **certain** in its own basis and **50/50** in the other two:

| P("0") | Z | X | Y |
|---|---|---|---|
| \|0⟩ | 1 | 0.5 | 0.5 |
| \|1⟩ | 0 | 0.5 | 0.5 |
| \|+⟩ | 0.5 | **1** | 0.5 |
| \|−⟩ | 0.5 | **0** | 0.5 |
| \|+i⟩ | 0.5 | 0.5 | **1** |
| \|−i⟩ | 0.5 | 0.5 | **0** |

This solves the puzzle from L1-05: \|+⟩ and \|−⟩ look identical in Z-basis counts, but in the X basis one always gives 0 and the other always gives 1.

## Expected output
```
   ┌───┐┌───┐ ░ ┌─────┐┌───┐
q: ┤ H ├┤ S ├─░─┤ Sdg ├┤ H ├
   └───┘└───┘ ░ └─────┘└───┘
P(outcome 0)    Z-basis  X-basis  Y-basis
  |0 >            1.00     0.50     0.50
  |1 >            0.00     0.50     0.50
  |+ >            0.50     1.00     0.50
  |- >            0.50     0.00     0.50
  |+i>            0.50     0.50     1.00
  |-i>            0.50     0.50     0.00

|+> vs |-> in Z basis: {'1': 497, '0': 503} {'1': 497, '0': 503}  (look the same)
|+> vs |-> in X basis: {'0': 1000} {'1': 1000}  (clearly different)
```

## Run it
```
python levels/L1_foundations/L1_12_measure_in_x_and_y_bases/qiskit_impl.py
```

## Framework differences
- All three: apply the rotation gates yourself, then measure (what we do here).
- **PennyLane** shortcut: `qml.counts(qml.PauliX(0))` measures in the X basis directly and handles the rotation for you.
- Why S† and not S for Y? S† turns +y onto +x, then H turns +x onto +z. With S you'd map +i onto −x and the outcomes would be swapped.

## Buggy variant
`buggy/*_y_basis_missing_sdg.py`: the Y-basis rotation forgets S† and only applies H, which is actually the X basis. \|+i⟩ gives 50/50 instead of a certain "0". The Z- and X-basis rows are still correct, so only a test that covers the Y basis catches it.

## Exercise
Measure the state made by RY(π/3) in all three bases. Compare with its Bloch vector from L1-10: P("0") = (1 + component) / 2 for each axis.

## What I learned
- Basis change before measurement.
- Bug to watch for: the Y-basis rotation forgets S† and only applies H, which is actually the X basis. |+i⟩ gives 50/50 instead of a certain "0".
