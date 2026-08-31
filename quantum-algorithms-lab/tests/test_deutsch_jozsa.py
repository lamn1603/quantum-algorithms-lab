import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.algorithms.deutsch_jozsa import (
    make_balanced_oracle,
    make_constant_oracle,
    run_deutsch_jozsa,
)


def test_constant_oracle_detected():
    n = 3
    oracle = make_constant_oracle(n, value=0)
    result = run_deutsch_jozsa(n, oracle)
    assert result.is_constant is True


def test_constant_oracle_with_flip_detected():
    n = 3
    oracle = make_constant_oracle(n, value=1)
    result = run_deutsch_jozsa(n, oracle)
    assert result.is_constant is True


def test_balanced_oracle_detected():
    n = 4
    oracle = make_balanced_oracle(n, seed=1)
    result = run_deutsch_jozsa(n, oracle)
    assert result.is_constant is False


def test_single_query_suffices():
    """Vérifie que l'algorithme donne une réponse déterministe en un seul essai."""
    n = 3
    oracle = make_balanced_oracle(n, seed=99)
    result = run_deutsch_jozsa(n, oracle, shots=1)
    assert result.is_constant is False
