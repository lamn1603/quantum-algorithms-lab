import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.algorithms.vqe import build_hamiltonian, exact_ground_state_energy, run_vqe


def test_exact_energy_is_computed():
    H = build_hamiltonian()
    energy = exact_ground_state_energy(H)
    assert isinstance(energy, float)
    assert energy < 0  # attendu pour ce jeu de coefficients


def test_vqe_converges_close_to_exact():
    H = build_hamiltonian()
    result = run_vqe(H, seed=3)

    error = abs(result.ground_state_energy_vqe - result.ground_state_energy_exact)
    assert error < 0.05


def test_vqe_energy_history_is_recorded():
    H = build_hamiltonian()
    result = run_vqe(H, seed=1)
    assert len(result.energy_history) > 0
