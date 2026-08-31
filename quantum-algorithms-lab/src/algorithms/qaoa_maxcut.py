"""
QAOA appliqué au problème MaxCut
=================================

Le Quantum Approximate Optimization Algorithm (QAOA) est un algorithme
variationnel hybride quantique-classique conçu pour approcher la solution
de problèmes d'optimisation combinatoire.

Ici, on l'applique à MaxCut : étant donné un graphe, on cherche à partitionner
ses sommets en deux ensembles de façon à maximiser le nombre d'arêtes coupées.
C'est un problème NP-difficile, souvent utilisé comme banc d'essai pour les
algorithmes quantiques d'optimisation.

Référence : Farhi, E., Goldstone, J., Gutmann, S. (2014).
"A Quantum Approximate Optimization Algorithm." arXiv:1411.4028
"""

from __future__ import annotations

from dataclasses import dataclass, field

import networkx as nx
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from scipy.optimize import minimize


@dataclass
class QAOAResult:
    best_bitstring: str
    best_cut_value: int
    optimal_params: np.ndarray
    cost_history: list = field(default_factory=list)
    counts: dict = field(default_factory=dict)


def build_example_graph() -> nx.Graph:
    """Graphe non orienté simple à 5 sommets utilisé comme cas d'étude."""
    graph = nx.Graph()
    graph.add_edges_from([(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (0, 4)])
    return graph


def cut_value(bitstring: str, graph: nx.Graph) -> int:
    """Nombre d'arêtes coupées par la partition encodée dans bitstring."""
    return sum(
        1
        for u, v in graph.edges()
        if bitstring[u] != bitstring[v]
    )


def qaoa_circuit(graph: nx.Graph, gamma: list[float], beta: list[float]) -> QuantumCircuit:
    """Construit le circuit QAOA à p couches pour MaxCut sur `graph`."""
    n = graph.number_of_nodes()
    p = len(gamma)
    qc = QuantumCircuit(n, n)

    # État initial : superposition uniforme
    qc.h(range(n))

    for layer in range(p):
        # Hamiltonien de coût : rotation ZZ sur chaque arête
        for u, v in graph.edges():
            qc.cx(u, v)
            qc.rz(2 * gamma[layer], v)
            qc.cx(u, v)

        # Hamiltonien de mélange : rotation X sur chaque qubit
        for qubit in range(n):
            qc.rx(2 * beta[layer], qubit)

    qc.measure(range(n), range(n))
    return qc


def expected_cost(params: np.ndarray, graph: nx.Graph, p: int, backend, shots: int = 512) -> float:
    gamma, beta = params[:p], params[p:]
    qc = qaoa_circuit(graph, gamma, beta)
    transpiled = transpile(qc, backend)
    counts = backend.run(transpiled, shots=shots).result().get_counts()

    avg_cut = sum(cut_value(bits[::-1], graph) * n for bits, n in counts.items()) / shots
    # On minimise l'opposé du coût car scipy.optimize.minimize minimise par défaut
    return -avg_cut


def run_qaoa(graph: nx.Graph, p: int = 2, seed: int = 7, shots: int = 1024) -> QAOAResult:
    backend = AerSimulator()
    rng = np.random.default_rng(seed)
    init_params = rng.uniform(0, np.pi, size=2 * p)

    history: list[float] = []

    def callback(params):
        history.append(-expected_cost(params, graph, p, backend, shots=256))

    opt = minimize(
        expected_cost,
        init_params,
        args=(graph, p, backend),
        method="COBYLA",
        options={"maxiter": 80},
        callback=callback,
    )

    gamma, beta = opt.x[:p], opt.x[p:]
    final_circuit = qaoa_circuit(graph, gamma, beta)
    transpiled = transpile(final_circuit, backend)
    counts = backend.run(transpiled, shots=shots).result().get_counts()

    best_bitstring = max(counts, key=lambda b: cut_value(b[::-1], graph))
    best_value = cut_value(best_bitstring[::-1], graph)

    return QAOAResult(
        best_bitstring=best_bitstring[::-1],
        best_cut_value=best_value,
        optimal_params=opt.x,
        cost_history=history,
        counts=counts,
    )


def brute_force_maxcut(graph: nx.Graph) -> tuple[str, int]:
    """Solution exacte par force brute, pour comparaison (petits graphes seulement)."""
    n = graph.number_of_nodes()
    best_bits, best_val = "0" * n, 0
    for i in range(2 ** n):
        bits = format(i, f"0{n}b")
        val = cut_value(bits, graph)
        if val > best_val:
            best_bits, best_val = bits, val
    return best_bits, best_val


if __name__ == "__main__":
    graph = build_example_graph()
    print(f"=== QAOA pour MaxCut sur un graphe à {graph.number_of_nodes()} sommets "
          f"et {graph.number_of_edges()} arêtes ===\n")

    exact_bits, exact_val = brute_force_maxcut(graph)
    print(f"Solution exacte (force brute) : {exact_bits} -> coupe de taille {exact_val}")

    result = run_qaoa(graph, p=2)
    print(f"Solution QAOA (p=2)          : {result.best_bitstring} "
          f"-> coupe de taille {result.best_cut_value}")
    print(f"Ratio d'approximation         : {result.best_cut_value / exact_val:.2%}")
