# L9-04 · Classical shadows

| | |
|---|---|
| Level | L9 Quantum information tools · 9.1 Comparing states |
| Concept | Random single-qubit Pauli measurements: one data set estimates many observables |
| Qubits | 3 |
| Prerequisites | L9-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Each snapshot picks X, Y or Z at random for every qubit, rotates (X: H; Y: S† then H) and measures once. For a Pauli string O, one snapshot gives

∏ over non-identity positions (3·s if that qubit was measured in the right basis, else 0)

and the average over snapshots is unbiased for ⟨O⟩. The variance grows like 3^weight: local observables are cheap.

GHZ state, 20 000 snapshots:

| O | exact | shadow |
|---|---|---|
| ZZI | +1 | +0.987 ± 0.020 |
| ZII | 0 | +0.008 ± 0.012 |
| XXX | +1 | +1.014 ± 0.036 |
| YYX | −1 | −1.041 ± 0.037 |

Settings and outcomes come from a fixed seed, so all three frameworks produce the same shadow; PennyLane's built-in `qml.ClassicalShadow` gives the same estimates from that data.

## Expected output
```

        ┌───┐     ┌───┐             ░ ┌─┐      
   q_0: ┤ H ├──■──┤ H ├─────────────░─┤M├──────
        └───┘┌─┴─┐└───┘┌─────┐┌───┐ ░ └╥┘┌─┐   
   q_1: ─────┤ X ├──■──┤ Sdg ├┤ H ├─░──╫─┤M├───
             └───┘┌─┴─┐└─────┘└───┘ ░  ║ └╥┘┌─┐
   q_2: ──────────┤ X ├─────────────░──╫──╫─┤M├
                  └───┘             ░  ║  ║ └╥┘
meas: 3/═══════════════════════════════╩══╩══╩═
                                       0  1  2 
ghz: 20000 snapshots
  observable   exact           shadow
  ZZI         +1.000   +0.987 ± 0.020
  IZZ         +1.000   +1.021 ± 0.020
  ZII         +0.000   +0.008 ± 0.012
  XXX         +1.000   +1.014 ± 0.036
  YYX         -1.000   -1.041 ± 0.037
  XYY         -1.000   -0.998 ± 0.036
  IYI         +0.000   +0.011 ± 0.012
  XIZ         +0.000   +0.013 ± 0.021
  IXI         +0.000   -0.012 ± 0.012
rotated: 20000 snapshots
  observable   exact           shadow
  ZZI         +0.573   +0.594 ± 0.021
  IZZ         +0.573   +0.604 ± 0.021
  ZII         +0.921   +0.914 ± 0.010
  XXX         +0.000   +0.036 ± 0.037
  YYX         +0.000   -0.028 ± 0.037
  XYY         +0.000   +0.018 ± 0.037
  IYI         -0.783   -0.772 ± 0.011
  XIZ         +0.000   -0.013 ± 0.021
  IXI         +0.000   +0.002 ± 0.012

```

## Run it
```
python levels/L9_quantum_information_tools/L9_04_classical_shadows/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Outcome probabilities | `Statevector(qc.reverse_bits()).probabilities()` | `qml.probs` | \|ψ\|² from `Simulator` |
| Built-in shadows | none | `qml.classical_shadow`, `qml.ClassicalShadow` (recipes 0 = X, 1 = Y, 2 = Z) | none |

## Buggy variant
`buggy/*_y_rotation_missing_sdg.py`: the Y-basis rotation forgets S† before H, so "Y" snapshots really measure X.

| Test | Catches the bug? |
|---|---|
| any observable without Y | **no** |
| YYX, XYY on the rotated state (both 0) | **no** |
| IYI on GHZ (0) | **no** |
| YYX on GHZ | **yes**: +1.04 instead of −1 |
| IYI on the rotated state | **yes**: 0.01 instead of −0.78 |
| exact average of the estimator equals ⟨O⟩ | **yes** |

**Testing lesson:** compute the estimator's exact average from the setting probabilities. It checks unbiasedness without any sampling noise.

## Exercise
How many snapshots would ZZZ need on GHZ for an error bar of 0.01? Use the 3^weight rule, then check.

## What I learned
- Random single-qubit Pauli measurements: one data set estimates many observables.
- Bug to watch for: the Y-basis rotation forgets S† before H, so "Y" snapshots really measure X.
- Testing: compute the estimator's exact average from the setting probabilities. It checks unbiasedness without any sampling noise.
