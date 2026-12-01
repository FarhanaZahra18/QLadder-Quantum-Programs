# L7-10 · Run on IBM hardware

| | |
|---|---|
| Level | L7 Noise & hardware · 7.3 Devices & benchmarking |
| Concept | Run a circuit on a real quantum computer and compare its counts with the ideal result |
| Qubits | 2 |
| Prerequisites | L7-09 |
| Frameworks | Qiskit (hardware) · PennyLane · Cirq (simulator) |

## What it does
The Bell circuit H q0 · CNOT 0 → 1 ideally gives 00 and 11 with probability ½ each.

| Step | How |
|---|---|
| Account | free IBM Quantum Open Plan, key saved once with `QiskitRuntimeService.save_account` (never in the repo) |
| Backend | least busy real QPU of the instance `qpd-open` |
| Compile | `generate_preset_pass_manager(optimization_level=1, backend=…)` to the device's native gates and qubits |
| Run | `SamplerV2`, 1024 shots, done once by `run_on_ibm.py` |
| Save | `hardware_counts.json`: backend, job id, date, physical qubits, counts (q0-first) |
| Test | all frameworks compare the saved counts with their ideal simulation, offline |

Pass criteria for the real run: P(00) + P(11) > 0.85, |P(00) − P(11)| < 0.1, and total variation distance from ideal < 0.15. Some 01 and 10 must appear, since a real device is noisy.

## Expected output
```

        ┌───┐      ░ ┌─┐   
   q_0: ┤ H ├──■───░─┤M├───
        └───┘┌─┴─┐ ░ └╥┘┌─┐
   q_1: ─────┤ X ├─░──╫─┤M├
             └───┘ ░  ║ └╥┘
meas: 2/══════════════╩══╩═
                      0  1 
ideal (q0-first): {'00': 0.4999999999999999, '01': 0.0, '10': 0.0, '11': 0.4999999999999999}
hardware: ibm_kingston | job dbvmf65s2omc73884ov0 | 2026-11-19 21:18 UTC
hardware probabilities: {'00': 0.4932, '01': 0.0059, '10': 0.0117, '11': 0.4893}
distance from ideal (TVD): 0.0176

```

## Run it
```
python levels/L7_noise_hardware/L7_10_ibm_hardware/run_on_ibm.py          (once, needs the IBM account)
python levels/L7_noise_hardware/L7_10_ibm_hardware/qiskit_impl.py
```
`run_on_ibm.py --fake` does an offline dry run with `FakeFez` and refuses to overwrite the saved real run unless given `--force`.

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Real hardware | IBM through `qiskit-ibm-runtime` (used) | IBM through the `pennylane-qiskit` plugin (not used) | Google hardware, not public |
| Here | sends the job, saves the counts | simulates, reads the saved counts | simulates, reads the saved counts |
| Result keys | little-endian (q1 q0), reversed when saving | q0-first | q0-first |

## Buggy variant
`buggy/*_missing_cnot.py`: the CNOT is left out, so the circuit makes \|+⟩\|0⟩: 00 and 10 with probability ½ each.

| Test | Catches the bug? |
|---|---|
| P(00) = 0.5 | **no** |
| full distribution equals the ideal | **yes**: P(11) = 0, distance 0.5 |
| buggy simulation vs real hardware counts | **yes**: distance > 0.3 |

**Testing lesson:** checking one outcome is not enough. Compare the whole distribution.

## Exercise
Rerun with the CNOT replaced by CZ (and no other change). Predict first: the ideal counts, and what the real device shows.

## What I learned
- Run a circuit on a real quantum computer and compare its counts with the ideal result.
- Bug to watch for: the CNOT is left out, so the circuit makes |+⟩|0⟩: 00 and 10 with probability ½ each.
- Testing: checking one outcome is not enough. Compare the whole distribution.
