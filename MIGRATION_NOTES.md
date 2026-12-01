# Migration notes

Library behaviour that caused bugs or surprises while building this dataset.
Versions: Qiskit 2.6.2, Qiskit Aer 0.18.2, PennyLane 0.45.1, Cirq 1.7.0.
Check these first if you port a program or upgrade a library.

## Bit order (all frameworks)
- This dataset is **q0-first**: in a bitstring, the leftmost bit is qubit 0.
- PennyLane and Cirq are already q0-first.
- Qiskit is little-endian (q0 is the rightmost bit). Our Qiskit code reverses the keys of `get_counts()` and uses `reverse_bits()` / `reverse_qargs()` when comparing with a statevector or unitary.
- Qiskit's `ctrl_state` is little-endian too: `ctrl_state="01"` means q0 = 1.
- A bit-order mistake gives no error, only the wrong qubit. See L10-05.

## Qiskit / Qiskit Aer
- Aer's `depolarizing_error(λ, 1)` means ρ → (1−λ)ρ + λ·I/2. For the Pauli form used here (X, Y, Z each with probability p/3), pass λ = 4p/3.
- `Statevector.evolve()` with a large `SparsePauliOp` (17 qubits) builds a dense matrix and runs out of memory. Apply the Pauli terms one by one, or use a circuit.
- On IBM hardware the native two-qubit gate is CZ (`ibm_kingston`, `ibm_marrakesh`), not CX. After transpilation, read results through the final layout (`transpiled.layout`), or the answer comes from the wrong physical qubits.

## PennyLane
- `qml.math.vn_entropy`, `qml.math.mutual_info` and `qml.math.relative_entropy` use the natural log by default. Pass `base=2` for bits.
- `qml.AmplitudeDamping(1.0)` leaves about 4e-8 of coherence instead of exactly 0. Use a tolerance in tests.
- A seeded device (`seed=...`) gives new counts on every call of the same QNode. For reproducible repeats, create a new device per seed.
- Shots are set with the `qml.set_shots` decorator. Mid-circuit measurement with feed-forward under shots needs `mcm_method="one-shot"`.
- `default.clifford` needs `stim`, and `default.tensor` needs `quimb`. Neither is in the pinned requirements, so L9-10 and L9-11 use other routes.

## Cirq
- `cirq.unitary(circuit)` covers only the qubits used in the circuit. If a qubit is idle, pad it with `cirq.I` so the matrix has the size you expect.

## pytest
- `pytest -q` together with `-q` in `addopts` (pytest.ini) becomes `-qq` and hides the final summary line. Run plain `pytest`.
- Hypothesis (L10-04) is an extra dependency; it is pinned in `requirements.txt`.
