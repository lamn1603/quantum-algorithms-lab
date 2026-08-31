import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.algorithms.grover import optimal_iterations, run_grover


def test_optimal_iterations_formula():
    # N=16, M=1 -> pi/4 * sqrt(16) ~ 3.14 -> arrondi à 3
    assert optimal_iterations(4, 1) == 3


def test_grover_finds_marked_state():
    result = run_grover(4, ["1011"], shots=2048)
    assert result.most_likely == "1011"
    assert result.success_probability > 0.8


def test_grover_finds_one_of_multiple_targets():
    targets = ["0110", "1001"]
    result = run_grover(4, targets, shots=2048)
    assert result.most_likely in targets

    total_success = sum(result.counts.get(t, 0) for t in targets) / 2048
    assert total_success > 0.6
