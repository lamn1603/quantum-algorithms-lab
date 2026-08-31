"""
Algorithme de Deutsch-Jozsa
============================

Détermine en UNE seule évaluation si une fonction booléenne
f: {0,1}^n -> {0,1} est constante (même sortie pour toutes les entrées)
ou équilibrée (sortie 0 pour exactement la moitié des entrées, 1 pour l'autre moitié).

Un algorithme classique nécessiterait, dans le pire cas, 2^(n-1) + 1 évaluations.
L'algorithme quantique le fait en O(1) requête à l'oracle, illustrant
l'un des premiers exemples historiques d'avantage quantique exponentiel.

Référence : Deutsch, D. & Jozsa, R. (1992). "Rapid solution of problems by
quantum computation." Proc. R. Soc. Lond. A.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


@dataclass
class DeutschJozsaResult:
    is_constant: bool
    counts: dict
    circuit_depth: int
    n_qubits: int


def make_constant_oracle(n: int, value: int = 0) -> QuantumCircuit:
    """Oracle pour une fonction constante f(x) = value pour tout x."""
    oracle = QuantumCircuit(n + 1, name="Oracle (constante)")
    if value == 1:
        oracle.x(n)
    return oracle


def make_balanced_oracle(n: int, seed: int | None = None) -> QuantumCircuit:
    """
    Oracle pour une fonction équilibrée, construite à partir d'un masque
    binaire aléatoire b : f(x) = b·x (mod 2) via des portes CNOT.
    """
    rng = random.Random(seed)
    mask = rng.randint(1, (1 << n) - 1)  # au moins un bit à 1

    oracle = QuantumCircuit(n + 1, name="Oracle (équilibrée)")
    for qubit in range(n):
        if (mask >> qubit) & 1:
            oracle.cx(qubit, n)
    oracle.metadata = {"mask": format(mask, f"0{n}b")}
    return oracle


def deutsch_jozsa_circuit(n: int, oracle: QuantumCircuit) -> QuantumCircuit:
    """Construit le circuit complet de Deutsch-Jozsa pour n qubits d'entrée."""
    qc = QuantumCircuit(n + 1, n, name="Deutsch-Jozsa")

    # Le qubit auxiliaire est préparé dans |1>, tous les autres dans |0>
    qc.x(n)
    qc.barrier()

    # Mise en superposition uniforme (transformée de Hadamard)
    qc.h(range(n + 1))
    qc.barrier()

    # Application de l'oracle
    qc.compose(oracle, inplace=True)
    qc.barrier()

    # Interférence : seconde couche de Hadamard sur les qubits d'entrée
    qc.h(range(n))
    qc.barrier()

    qc.measure(range(n), range(n))
    return qc


def run_deutsch_jozsa(
    n: int, oracle: QuantumCircuit, shots: int = 1024
) -> DeutschJozsaResult:
    """Exécute l'algorithme et interprète le résultat."""
    qc = deutsch_jozsa_circuit(n, oracle)

    backend = AerSimulator()
    transpiled = transpile(qc, backend)
    job = backend.run(transpiled, shots=shots)
    counts = job.result().get_counts()

    # Si on mesure uniquement la chaîne de zéros, f est constante.
    zero_string = "0" * n
    is_constant = set(counts.keys()) == {zero_string}

    return DeutschJozsaResult(
        is_constant=is_constant,
        counts=counts,
        circuit_depth=transpiled.depth(),
        n_qubits=n,
    )


if __name__ == "__main__":
    N = 4

    print(f"=== Deutsch-Jozsa avec n={N} qubits d'entrée ===\n")

    for label, oracle in [
        ("constante", make_constant_oracle(N, value=1)),
        ("équilibrée", make_balanced_oracle(N, seed=42)),
    ]:
        result = run_deutsch_jozsa(N, oracle)
        verdict = "constante" if result.is_constant else "équilibrée"
        print(f"Oracle réel : {label:12s} -> détecté : {verdict:12s} "
              f"(profondeur circuit={result.circuit_depth})")
        print(f"  Distribution des mesures : {result.counts}\n")
