# L7-08 · Circuit depth and optimisation

| | |
|---|---|
| Level | L7 Noise & hardware · 7.2 Compilation |
| Concept | Measure depth, width and gate count, and reduce them by removing redundant gates |
| Qubits | 3 |
| Prerequisites | L7-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Metric | Meaning | Why it matters on hardware |
|---|---|---|
| Depth | layers when each gate starts as early as possible | longer runtime means more decoherence |
| Width | number of qubits | limited by the device |
| Size | number of gates | every gate adds error |

The circuit has four redundant parts: H H, X X and CNOT CNOT cancel, and RZ(0.3) RZ(0.5) merge into RZ(0.8).

| | Depth | Width | Size |
|---|---|---|---|
| Before (all frameworks, matches the hand count) | 7 | 3 | 11 |
| After: Qiskit, PennyLane | 2 | 3 | 4 |
| After: Cirq | 3 | 3 | 4 |

Every optimised circuit has the same unitary as the original.

## Expected output
```

        ┌───┐      ┌───┐             ┌─────────┐          
q_0: ───┤ H ├──────┤ H ├─────■────■──┤ Ry(0.2) ├──────────
     ┌──┴───┴──┐┌──┴───┴──┐┌─┴─┐┌─┴─┐└─────────┘          
q_1: ┤ Rz(0.3) ├┤ Rz(0.5) ├┤ X ├┤ X ├─────■───────────────
     └──┬───┬──┘└─────────┘└───┘└───┘   ┌─┴─┐   ┌───┐┌───┐
q_2: ───┤ H ├───────────────────────────┤ X ├───┤ X ├┤ X ├
        └───┘                           └───┘   └───┘└───┘
     ┌─────────┐     
q_0: ┤ Ry(0.2) ├─────
     ├─────────┤     
q_1: ┤ Rz(0.8) ├──■──
     └──┬───┬──┘┌─┴─┐
q_2: ───┤ H ├───┤ X ├
        └───┘   └───┘
before: {'depth': 7, 'width': 3, 'size': 11}
after:  {'depth': 2, 'width': 3, 'size': 4}
same unitary: True

```

## Run it
```
python levels/L7_noise_hardware/L7_08_depth_optimisation/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 2 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_08_hardware.py`.

| Circuit | Compiled depth | CZ gates | Distance from ideal |
|---|---|---|---|
| before | 24 | 3 | 0.023 |
| after | 11 | 1 | 0.014 |

Compiled with optimization level 0, so IBM's compiler kept the redundant gates. The optimised circuit is shorter and closer to ideal.

```
python levels/L7_noise_hardware/L7_08_depth_optimisation/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Optimise | `InverseCancellation` + `CommutativeCancellation` | `cancel_inverses` + `merge_rotations` | `optimize_for_target_gateset(CZTargetGateset)` |
| Gates after | RY, RZ, H, CNOT (unchanged types) | RY, RZ, H, CNOT | PhasedXZ and CZ: H · CNOT becomes CZ · PhXZ, so depth 3 |
| Depth | `qc.depth()` | `qml.specs(node)().resources.depth` | `len(circuit)` (moments, gates packed early) |

## Buggy variant
`buggy/*_width_counted_as_depth.py`: the metrics report the number of qubits as the depth.

| Test | Catches the bug? |
|---|---|
| GHZ circuit has depth 3 | **no**: GHZ on 3 qubits has depth 3 and width 3 |
| depth after ≤ depth before | **no**: 3 ≤ 3 |
| optimised circuit is equivalent | **no** |
| depth before = hand count (7) | **yes** |
| optimisation reduces depth | **yes**: it seems to remove nothing |

**Testing lesson:** pick test inputs where the quantities you could confuse have different values. On GHZ, depth and width are equal, so the test cannot tell them apart.

## Exercise
Add `("h", 1)` before the last gate in `PROGRAM`. Predict first: the depth before and after optimisation in each framework.

## What I learned
- Measure depth, width and gate count, and reduce them by removing redundant gates.
- Bug to watch for: the metrics report the number of qubits as the depth.
- Testing: pick test inputs where the quantities you could confuse have different values. On GHZ, depth and width are equal, so the test cannot tell them apart.
- On IBM hardware the optimised circuit (depth 11, 1 CZ) was closer to ideal than the original (depth 24, 3 CZ).
