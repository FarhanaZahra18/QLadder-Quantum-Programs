"""L1-01 Create and measure one qubit (Qiskit).

A new qubit always starts in |0>. Measuring it gives 0 every time.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)  # one qubit, starts in |0>
    qc.measure_all()        # measure it into a classical register called "meas"
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    sampler = StatevectorSampler(seed=seed)
    result = sampler.run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    print(build_circuit().draw())
    print("Counts:", run())
