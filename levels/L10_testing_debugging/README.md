# L10 Testing & debugging

Testing and debugging quantum programs: assertions, statistical tests, equivalence checking, property-based and mutation testing, common bugs.

**Programs:** 7 (7 Core) · **Prerequisites:** Any earlier level · **Run on IBM hardware:** 0

Each program is written in Qiskit, PennyLane and Cirq, has a `buggy/` variant with one seeded bug, and a test file that checks the correct versions pass and the buggy ones are caught.

## Programs

| ID | Program | Topic | Qubits | Priority | Seeded bug | Hardware |
|---|---|---|---|---|---|---|
| L10-01 | [Statevector assertions](L10_01_statevector_assertions/README.md) | Checking results | 2 | Core | `exact_counts_assertion` |  |
| L10-02 | [Statistical test on counts](L10_02_chi_square_counts/README.md) | Checking results | 2 | Core | `wrong_degrees_of_freedom` |  |
| L10-03 | [Circuit equivalence checking](L10_03_circuit_equivalence/README.md) | Checking results | 3 | Core | `global_phase_not_ignored` |  |
| L10-04 | [Property-based circuit testing](L10_04_property_based_testing/README.md) | Checking results | 2 | Core | `phase_sign_flipped` |  |
| L10-05 | [Bit-ordering bug](L10_05_bit_ordering_bug/README.md) | Common bugs | 2 | Core | `wrong_endianness` |  |
| L10-06 | [Missing/extra measurement bug](L10_06_measurement_placement_bug/README.md) | Common bugs | 2 | Core | `missing_measurement` |  |
| L10-07 | [Mutation testing demo](L10_07_mutation_testing/README.md) | Common bugs | 3 | Core | `equivalent_mutant_counted` |  |

Work through them in ID order; each README lists its own prerequisites.

## Run this level's tests
```
pytest levels/L10_testing_debugging
```
