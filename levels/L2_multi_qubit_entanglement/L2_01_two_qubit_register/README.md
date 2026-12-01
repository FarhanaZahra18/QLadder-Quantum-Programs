# L2-01 · Two-qubit register and bit ordering

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.1 Multi-qubit gates |
| Concept | Tensor product, and how frameworks order bits |
| Qubits | 2 |
| Prerequisites | L1-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Two qubits have four basis states. The joint state is the **tensor product** (Kronecker product) of the single-qubit states.
This program puts qubit 0 and qubit 1 in each of \|0⟩/\|1⟩ and shows how each framework **writes** the result.

## The big gotcha: bit order (endianness)
| X on qubit 0 only | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Bitstring | **"01"** | "10" | "10" |
| Qubit 0 is written | on the **right** | on the left | on the left |
| Statevector index | 1 | 2 | 2 |
| Tensor product order | kron(q1, q0) | kron(q0, q1) | kron(q0, q1) |

- **Qiskit is little-endian:** qubit 0 is the least significant (rightmost) bit.
- **PennyLane and Cirq are big-endian:** qubit 0 is the leftmost bit, like reading left to right.

Neither is wrong. But comparing results across frameworks, or reading a Qiskit histogram as if it were textbook notation, silently swaps qubits.
`counts_q0_first()` converts every framework to one shared convention (qubit 0 on the left), so all three agree.

## Expected output
```
     ┌───┐
q_0: ┤ X ├
     └───┘
q_1: ─────
          
X on qubit 0 only:
  native Qiskit bitstring: {'01': 100}   <- qubit 0 is on the RIGHT
  qubit-0-first          : {'10': 100}
  statevector            : [0.+0.j 1.+0.j 0.+0.j 0.+0.j]  (index 1 = |q1 q0> = |01>)
H on qubit 0 only, statevector: [ 0.707+0.j  0.707+0.j  0.   +0.j -0.   +0.j]
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_01_two_qubit_register/qiskit_impl.py
python levels/L2_multi_qubit_entanglement/L2_01_two_qubit_register/pennylane_impl.py
```

## Buggy variants
`buggy/*_bit_order.py`, a different mistake per framework:
- **Qiskit:** forgets to reverse the bitstring.
- **PennyLane / Cirq:** reverses it anyway (code copied from Qiskit), which breaks a correct ordering.

Both are among the most common bugs in real quantum code, and they cause no error message: the program runs and silently reports the wrong qubit.

## Exercise
In each framework, prepare qubit 0 = 0, qubit 1 = 1. Write down what each prints before running it.

## What I learned
- Tensor product, and how frameworks order bits.
- Bug to watch for: bit order. Qiskit code that forgets to reverse the bitstring, or PennyLane/Cirq code that reverses it anyway; no error appears, the program just reports the wrong qubit.
