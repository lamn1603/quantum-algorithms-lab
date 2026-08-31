"""
Variational Quantum Eigensolver (VQE)
=======================================

Algorithme hybride quantique-classique permettant d'estimer l'énergie de
l'état fondamental (la plus petite valeur propre) d'un Hamiltonien, en
combinant un circuit paramétré (ansatz) exécuté sur un ordinateur quantique
avec une boucle d'optimisation classique.

On l'illustre ici sur un Hamiltonien de spin à 2 qubits de la forme
H = a·Z0 + b·Z1 + c·Z0Z1 + d·X0X1, dont la plus petite valeur propre est
calculée exactement par diagonalisation pour servir de référence.

Référence : Peruzzo, A. et al. (2014). "A variational eigenvalue solver
on a photonic quantum processor." Nature Communications.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import SparsePauliOp, Statevector
from qiskit_aer import AerSimulator
from scipy.optimize import minimize

# Matrices de Pauli
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]])
Z = np.array([[1, 0], [0, -1]])


@dataclass
class VQEResult:
    ground_state_energy_exact: float
    ground_state_energy_vqe: float
    optimal_params: np.ndarray
    energy_history: list = field(default_factory=list)


def build_hamiltonian(a=0.5, b=-0.3, c=0.4, d=0.2) -> SparsePauliOp:
    """H = a*Z0 + b*Z1 + c*Z0Z1 + d*X0X1"""
    return SparsePauliOp.from_list([
        ("ZI", a),
        ("IZ", b),
        ("ZZ", c),
        ("XX", d),
    ])


def exact_ground_state_energy(hamiltonian: SparsePauliOp) -> float:
    matrix = hamiltonian.to_matrix()
    eigenvalues = np.linalg.eigvalsh(matrix)
    return float(np.min(eigenvalues))


def ansatz(params: np.ndarray) -> QuantumCircuit:
    """
    Ansatz matériel-efficace à 2 qubits, 2 couches :
    rotations RY/RZ paramétrées suivies d'un CNOT d'intrication.
    """
    qc = QuantumCircuit(2)
    qc.ry(params[0], 0)
    qc.ry(params[1], 1)
    qc.cx(0, 1)
    qc.rz(params[2], 0)
    qc.rz(params[3], 1)
    qc.cx(0, 1)
    qc.ry(params[4], 0)
    qc.ry(params[5], 1)
    return qc


def expectation_value(params: np.ndarray, hamiltonian: SparsePauliOp) -> float:
    """Calcule <psi(params)| H |psi(params)> par simulation exacte de vecteur d'état."""
    qc = ansatz(params)
    state = Statevector.from_instruction(qc)
    return float(np.real(state.expectation_value(hamiltonian)))


def run_vqe(hamiltonian: SparsePauliOp, seed: int = 3) -> VQEResult:
    rng = np.random.default_rng(seed)
    init_params = rng.uniform(0, 2 * np.pi, size=6)

    history: list[float] = []

    def callback(params):
        history.append(expectation_value(params, hamiltonian))

    opt = minimize(
        expectation_value,
        init_params,
        args=(hamiltonian,),
        method="COBYLA",
        options={"maxiter": 200},
        callback=callback,
    )

    exact = exact_ground_state_energy(hamiltonian)

    return VQEResult(
        ground_state_energy_exact=exact,
        ground_state_energy_vqe=opt.fun,
        optimal_params=opt.x,
        energy_history=history,
    )


if __name__ == "__main__":
    H = build_hamiltonian()
    print("=== VQE : recherche de l'état fondamental d'un Hamiltonien à 2 qubits ===\n")
    print(f"Hamiltonien : {H}\n")

    result = run_vqe(H)
    error = abs(result.ground_state_energy_vqe - result.ground_state_energy_exact)

    print(f"Énergie exacte (diagonalisation) : {result.ground_state_energy_exact:.6f}")
    print(f"Énergie estimée par VQE          : {result.ground_state_energy_vqe:.6f}")
    print(f"Erreur absolue                   : {error:.6f}")
    print(f"Itérations d'optimisation         : {len(result.energy_history)}")
