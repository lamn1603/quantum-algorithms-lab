"""
Algorithme de recherche de Grover
==================================

Recherche un ou plusieurs éléments marqués dans une base de données non
structurée de taille N = 2^n en O(sqrt(N)) requêtes à l'oracle, contre
O(N) pour le meilleur algorithme classique — un avantage quadratique.

Référence : Grover, L. K. (1996). "A fast quantum mechanical algorithm
for database search." Proc. 28th STOC.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import MCMTGate, ZGate
from qiskit_aer import AerSimulator


@dataclass
class GroverResult:
    counts: dict
    most_likely: str
    n_iterations: int
    success_probability: float
    circuit_depth: int


def optimal_iterations(n_qubits: int, n_marked: int = 1) -> int:
    """Nombre optimal d'itérations de Grover: floor(pi/4 * sqrt(N/M))."""
    n_states = 2 ** n_qubits
    return max(1, round(math.pi / 4 * math.sqrt(n_states / n_marked)))


def build_oracle(n: int, marked_states: list[str]) -> QuantumCircuit:
    """
    Construit un oracle qui inverse la phase des états marqués.
    Chaque état marqué est une chaîne binaire de longueur n (ex: "101").
    """
    oracle = QuantumCircuit(n, name="Oracle")
    for state in marked_states:
        # On amène l'état cible sur |11...1> en flippant les bits à 0,
        # applique un Z multi-contrôlé, puis on annule le flip.
        zero_positions = [i for i, bit in enumerate(reversed(state)) if bit == "0"]
        for i in zero_positions:
            oracle.x(i)

        if n == 1:
            oracle.z(0)
        else:
            oracle.append(MCMTGate(ZGate(), n - 1, 1), list(range(n)))

        for i in zero_positions:
            oracle.x(i)
    return oracle


def build_diffuser(n: int) -> QuantumCircuit:
    """Opérateur de diffusion (inversion autour de la moyenne)."""
    diffuser = QuantumCircuit(n, name="Diffuseur")
    diffuser.h(range(n))
    diffuser.x(range(n))

    if n == 1:
        diffuser.z(0)
    else:
        diffuser.append(MCMTGate(ZGate(), n - 1, 1), list(range(n)))

    diffuser.x(range(n))
    diffuser.h(range(n))
    return diffuser


def grover_circuit(n: int, marked_states: list[str], iterations: int | None = None) -> QuantumCircuit:
    if iterations is None:
        iterations = optimal_iterations(n, len(marked_states))

    oracle = build_oracle(n, marked_states)
    diffuser = build_diffuser(n)

    qc = QuantumCircuit(n, n, name="Grover")
    qc.h(range(n))
    qc.barrier()

    for _ in range(iterations):
        qc.compose(oracle, inplace=True)
        qc.compose(diffuser, inplace=True)
        qc.barrier()

    qc.measure(range(n), range(n))
    return qc, iterations


def run_grover(n: int, marked_states: list[str], shots: int = 2048) -> GroverResult:
    qc, iterations = grover_circuit(n, marked_states)

    backend = AerSimulator()
    transpiled = transpile(qc, backend)
    job = backend.run(transpiled, shots=shots)
    counts = job.result().get_counts()

    most_likely = max(counts, key=counts.get)
    success = sum(counts.get(s, 0) for s in marked_states) / shots

    return GroverResult(
        counts=counts,
        most_likely=most_likely,
        n_iterations=iterations,
        success_probability=success,
        circuit_depth=transpiled.depth(),
    )


if __name__ == "__main__":
    N_QUBITS = 4
    TARGETS = ["1011"]

    print(f"=== Grover : recherche de {TARGETS} parmi {2**N_QUBITS} états ===\n")

    result = run_grover(N_QUBITS, TARGETS)
    print(f"Itérations utilisées : {result.n_iterations}")
    print(f"État le plus probable : {result.most_likely}")
    print(f"Probabilité de succès : {result.success_probability:.2%}")
    print(f"Profondeur du circuit : {result.circuit_depth}")
    print(f"\nDistribution (top 5) :")
    for state, count in sorted(result.counts.items(), key=lambda x: -x[1])[:5]:
        print(f"  {state}: {count}")
