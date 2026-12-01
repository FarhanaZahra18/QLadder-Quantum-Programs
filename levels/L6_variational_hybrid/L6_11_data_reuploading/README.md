# L6-11 · Data re-uploading classifier

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | Encode the data many times: more uploads, more expressive model |
| Qubits | 1 |
| Prerequisites | L6-09, L6-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
One qubit, 3 layers. Each layer: **RY(x)** (upload the data again), then trainable RZ(a)·RY(b)·RZ(c). Output f(x) = ⟨Z⟩, label = sign(f).

| Uploads | f(x) is a Fourier series with frequencies | Sign changes on [0, 2π] |
|---|---|---|
| 1 | 0, 1 | at most 2 |
| 3 | 0, 1, 2, 3 | up to 6 |

(Schuld, Sweke and Meyer, 2021.)

| Task (x in [0, 2π]) | Needs | Here |
|---|---|---|
| sign(sin 3x) | frequency 3 | main task: 6 sign regions |
| sign(cos x) | frequency 1 | control task |

Training: 20 train and 20 test points (seeded, balanced), mean squared error, gradient descent (lr 0.5, 25 steps), parameter-shift gradients. Each step sends all 380 (weights, x) pairs in **one** batched call.

## Expected output
```

   ┌───────┐┌──────────┐┌──────────┐┌──────────┐┌───────┐┌──────────┐»
q: ┤ Ry(x) ├┤ Rz(w[0]) ├┤ Ry(w[1]) ├┤ Rz(w[2]) ├┤ Ry(x) ├┤ Rz(w[3]) ├»
   └───────┘└──────────┘└──────────┘└──────────┘└───────┘└──────────┘»
«   ┌──────────┐┌──────────┐┌───────┐┌──────────┐┌──────────┐┌──────────┐
«q: ┤ Ry(w[4]) ├┤ Rz(w[5]) ├┤ Ry(x) ├┤ Rz(w[6]) ├┤ Ry(w[7]) ├┤ Rz(w[8]) ├
«   └──────────┘└──────────┘└───────┘└──────────┘└──────────┘└──────────┘
task sign(sin3x): loss 0.638 -> 0.184 | train accuracy 1.00 | test accuracy 1.00
task sign(cosx): loss 1.334 -> 0.069 | train accuracy 1.00 | test accuracy 0.95
learned sign(f) on 24 grid points: ++++----++++----++++----
target  sign(sin 3x)             : ++++----++++----++++----

```

## Run it
```
python levels/L6_variational_hybrid/L6_11_data_reuploading/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Same parameter x in 3 gates | one `Parameter("x")` used 3 times | the same argument | one `sympy.Symbol("x")` |
| Batch of 380 runs | one `StatevectorEstimator` call | broadcasting arrays into one QNode call | gate matrices from `cirq.unitary`, applied in numpy (a sweep of 380 simulator runs per step was about 10× slower); a test checks it against `cirq.Simulator` |

## Buggy variant
`buggy/*_data_loaded_once.py`: x is uploaded only in the first layer (`UPLOAD_LAYERS = [0]`). The later layers collapse into one fixed rotation, so f(x) only has frequency 1.

| Test | Catches the bug? |
|---|---|
| loss falls during training | **no** |
| easy task sign(cos x) | **no**: train 0.95, test 0.95 |
| sign(sin 3x) | **yes**: train 0.60, test 0.45 (correct code: 1.00 / 1.00) |
| f with 1 upload fits exactly a + b·cos x + c·sin x | **yes**: a direct capacity check |

**Testing lesson:** an easy task can't tell a weak model from a strong one. Test with a target that actually needs the claimed capacity.

## Exercise
Set `LAYERS = 2`. Predict first: what is the highest frequency now? Can it still learn sign(sin 3x)?

## What I learned
- Encode the data many times: more uploads, more expressive model.
- Bug to watch for: x is uploaded only in the first layer (`UPLOAD_LAYERS = [0]`).
- Testing: an easy task can't tell a weak model from a strong one. Test with a target that actually needs the claimed capacity.
