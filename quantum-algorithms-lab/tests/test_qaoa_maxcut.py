import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.algorithms.qaoa_maxcut import (
    brute_force_maxcut,
    build_example_graph,
    cut_value,
    run_qaoa,
)


def test_cut_value_computation():
    graph = build_example_graph()
    # Partition triviale (tout à 0) -> aucune arête coupée
    assert cut_value("00000", graph) == 0


def test_brute_force_finds_valid_cut():
    graph = build_example_graph()
    bits, value = brute_force_maxcut(graph)
    assert len(bits) == graph.number_of_nodes()
    assert value == cut_value(bits, graph)
    assert value <= graph.number_of_edges()


def test_qaoa_approaches_optimal():
    graph = build_example_graph()
    _, exact_value = brute_force_maxcut(graph)
    result = run_qaoa(graph, p=2)

    # QAOA à p=2 devrait trouver au moins 80% de la coupe optimale
    assert result.best_cut_value / exact_value >= 0.8
