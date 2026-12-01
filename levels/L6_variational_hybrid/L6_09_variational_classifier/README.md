# L6-09 · Variational classifier

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | A trainable circuit as a binary classifier |
| Qubits | 2 |
| Prerequisites | L3-09, L6-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Part | Here |
|---|---|
| Encoding (L3-09) | RY(x0) on q0, RY(x1) on q1 |
| Trainable layer | RY(w0)·RY(w1), CNOT, RY(w2)·RY(w3) |
| Output | f(x) = ⟨Z0⟩ + b, label = sign(f) |
| Data | 40 points in [0, π]², seeded; labelled by a "teacher" circuit with known weights, so the task is learnable; classes exactly balanced (10/10 in train and in test) |
| Loss | mean squared error on 20 training points |
| Training | gradient descent, lr 0.5, 60 steps; parameter-shift gradients for w, exact gradient for b |
| Evaluation | accuracy on 20 **unseen** test points |

All 20 points run in **one** call per weight setting (batching), so training is about 540 calls, not 10,000 circuits.

## Expected output
```

     ┌──────────┐┌──────────┐     ┌──────────┐
q_0: ┤ Ry(x[0]) ├┤ Ry(w[0]) ├──■──┤ Ry(w[2]) ├
     ├──────────┤├──────────┤┌─┴─┐├──────────┤
q_1: ┤ Ry(x[1]) ├┤ Ry(w[1]) ├┤ X ├┤ Ry(w[3]) ├
     └──────────┘└──────────┘└───┘└──────────┘
data: 20 train (10 of class +1), 20 test (10 of class +1)
loss (MSE) at steps 0 / 10 / 30 / 60: 0.4755 / 0.4294 / 0.3942 / 0.3595
trained weights [ 0.54  -1.227  0.413  0.1  ] bias 0.303
train accuracy 0.85 | test accuracy 0.85

```

## Run it
```
python levels/L6_variational_hybrid/L6_09_variational_classifier/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Batch of inputs | `StatevectorEstimator` with an array of parameter values | pass arrays to `qml.RY` (broadcasting) | `simulate_expectation_values_sweep` with a list of `ParamResolver`s |
| Parameters | `ParameterVector`; Qiskit **sorts** them by name (w before x) | plain arguments | `sympy` symbols |
| Built-in trainers | `qiskit_machine_learning` (separate, not used) | optimisers + autodiff (not used) | none |

## Buggy variant
`buggy/*_labels_mismatched.py`: the training labels are shifted by one position (`np.roll`), so each input gets its neighbour's label.

| Test | Catches the bug? |
|---|---|
| loss falls during training | **no**: 1.54 → 0.92 |
| training accuracy beats chance | **no**: 0.60 on its own (wrong) pairs |
| test accuracy on held-out data | **yes**: 0.45 instead of 0.85 |
| compare the training labels with the source data | **yes** |

**Testing lesson:** training metrics are measured against the same broken labels, so they can't see a data-pipeline bug. Always keep a held-out test set built separately.

## Exercise
Train for 200 steps instead of 60. Does the test accuracy keep improving? Then change `TEACHER_W` and predict: will the model still learn it?

## What I learned
- A trainable circuit as a binary classifier.
- Bug to watch for: the training labels are shifted by one position (`np.roll`), so each input gets its neighbour's label.
- Testing: training metrics are measured against the same broken labels, so they can't see a data-pipeline bug. Always keep a held-out test set built separately.
