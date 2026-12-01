# L7-06 · Transpile to native gates

| | |
|---|---|
| Level | L7 Noise & hardware · 7.2 Compilation |
| Concept | Rewrite a circuit into a device's native gates and fit it to the device's qubit connections |
| Qubits | 3 |
| Prerequisites | L3-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program: H q0, Toffoli (q0, q1 → q2), CNOT q0 → q2, RY(0.7) q1.

Device: a line q0 – q1 – q2, so q0 and q2 are **not** connected.

| Step | Why |
|---|---|
| Decompose | the device only runs a few gate types (no Toffoli, no H) |
| Route | two-qubit gates on q0–q2 need SWAPs through q1 |
| Check | native gates only · every two-qubit gate on a connected pair · same unitary as the program |

| Framework | Native set used here | Two-qubit gates after compiling |
|---|---|---|
| Qiskit | rz, sx, x, cx | 10 cx |
| PennyLane | RX, RY, RZ, CNOT | 16 CNOT |
| Cirq | PhasedXZ, CZ | 15 CZ |

Without routing the program needs 7 (Cirq: 9). Routing roughly doubles the two-qubit gate count, and two-qubit gates are the noisiest gates on hardware.

## Expected output
```

     ┌───┐                     
q_0: ┤ H ├──■────■─────────────
     └───┘  │    │  ┌─────────┐
q_1: ───────■────┼──┤ Ry(0.7) ├
          ┌─┴─┐┌─┴─┐└─────────┘
q_2: ─────┤ X ├┤ X ├───────────
          └───┘└───┘           
compiled gate counts: {'rz': 14, 'cx': 10, 'sx': 5} | depth 23
only native gates: True
two-qubit gates on pairs: [(0, 1), (1, 0), (1, 2), (2, 1)] | all coupled: True
same operation as the program (layout undone): True

```

## Run it
```
python levels/L7_noise_hardware/L7_06_transpile_native_gates/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 1 circuit × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_06_hardware.py`.

| Compiled gates | Depth | Physical qubits | Distance from ideal |
|---|---|---|---|
| rz 25, sx 21, cz 10, measure 3 | 41 | [149, 148, 150] | 0.031 |

IBM Heron's native two-qubit gate is CZ, not CX.

```
python levels/L7_noise_hardware/L7_06_transpile_native_gates/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Compile | `transpile(basis_gates=…, coupling_map=…)` | `decompose` → `transpile(coupling_map=…)` → `decompose` | `optimize_for_target_gateset` → `RouteCQC` → optimise again |
| Qubit relabelling | layout stored in the circuit, undone by `Operator.from_circuit` | SWAPs are not undone: output equals the program only with q1 ↔ q2 relabelled | initial and final maps returned by `route_circuit` |
| Equivalence check | `Operator.equiv` | search over wire relabellings, compare unitaries | `assert_circuits_have_same_unitary_given_final_permutation` |

Transpiling is most developed in Qiskit. PennyLane and Cirq need more manual steps.

## Buggy variant
`buggy/*_coupling_map_ignored.py`: the compiler gets the native gate set but not the coupling map.

| Test | Catches the bug? |
|---|---|
| only native gates | **no** |
| same unitary as the program | **no**: a simulator connects every qubit to every other |
| every two-qubit gate on a connected pair | **yes**: gates on q0–q2 remain |
| routing adds two-qubit gates | **yes** |

**Testing lesson:** a simulator accepts circuits that hardware rejects. Check device constraints directly instead of relying on simulated output.

## Exercise
Change the device to a triangle (add (0, 2) to `COUPLING`). Predict first: how many two-qubit gates does each framework need now, and which buggy test still fails?

## What I learned
- Rewrite a circuit into a device's native gates and fit it to the device's qubit connections.
- Bug to watch for: the compiler gets the native gate set but not the coupling map.
- Testing: a simulator accepts circuits that hardware rejects. Check device constraints directly instead of relying on simulated output.
- On IBM hardware the native two-qubit gate is CZ, not CX: the compiled circuit used 10 CZs.
