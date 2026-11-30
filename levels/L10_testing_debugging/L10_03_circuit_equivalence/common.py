"""L10-03 shared data: are two 3-qubit circuits the same operation?

Two circuits are equivalent when their unitaries agree up to a global phase: V = e^(i a) U. A global phase
cannot be observed. Test: |Tr(U^dagger V)| = d (d = 8 for 3 qubits) <=> V = e^(i a) U, and then
a = arg Tr(U^dagger V). Comparing matrices entry by entry is too strict: RZ(t) and P(t) differ only by
e^(-i t/2). But a global phase of a gate becomes a relative phase once the gate is controlled, so CRZ(t) and
CP(t) are genuinely different.
Each pair: (circuit A, circuit B, equivalent?, kind) where kind is "exact", "phase" (equal up to a global phase
that is not 1) or "different".
"""
N = 3
TOFFOLI = [("h", 2), ("cx", 1, 2), ("tdg", 2), ("cx", 0, 2), ("t", 2), ("cx", 1, 2), ("tdg", 2), ("cx", 0, 2),
           ("t", 1), ("t", 2), ("h", 2), ("cx", 0, 1), ("t", 0), ("tdg", 1), ("cx", 0, 1)]
PAIRS = {
    "swap_from_3cx": ([("swap", 0, 1)], [("cx", 0, 1), ("cx", 1, 0), ("cx", 0, 1)], True, "exact"),
    "toffoli_decomposition": ([("ccx", 0, 1, 2)], TOFFOLI, True, "exact"),
    "cz_from_cx": ([("cz", 0, 1)], [("h", 1), ("cx", 0, 1), ("h", 1)], True, "exact"),
    "ccz_symmetric": ([("ccz", 0, 1, 2)], [("ccz", 2, 0, 1)], True, "exact"),
    "rz_vs_p": ([("rz", 0.7, 2)], [("p", 0.7, 2)], True, "phase"),
    "y_vs_zx": ([("y", 0)], [("x", 0), ("z", 0)], True, "phase"),
    "hadamard_from_rotations": ([("h", 1)], [("rz", 1.5707963267948966, 1), ("rx", 1.5707963267948966, 1),
                                             ("rz", 1.5707963267948966, 1)], True, "phase"),
    "crz_vs_cp": ([("crz", 0.7, 0, 1)], [("cp", 0.7, 0, 1)], False, "different"),
    "cx_reversed": ([("cx", 0, 1)], [("cx", 1, 0)], False, "different"),
    "t_vs_s": ([("t", 1)], [("s", 1)], False, "different"),
    "swap_typo": ([("swap", 0, 1)], [("cx", 0, 1), ("cx", 1, 0), ("cx", 1, 0)], False, "different"),
}
